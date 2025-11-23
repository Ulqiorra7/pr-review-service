from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import random
from typing import List
from datetime import datetime

from app.database import get_db, create_tables
from app import models, schemas

create_tables()

app = FastAPI(
    title="PR Reviewer Assignment Service",
    version="1.0.0",
    openapi_url="/openapi.json"
)

@app.get("/")
def read_root():
    return {
        "message": "PR Reviewer Assignment Service",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

class ErrorCode:
    TEAM_EXISTS = "TEAM_EXISTS" 
    PR_EXISTS = "PR_EXISTS" 
    PR_MERGED = "PR_MERGED" 
    NOT_ASSIGNED = "NOT_ASSIGNED"
    NO_CANDIDATE = "NO_CANDIDATE" 
    NOT_FOUND = "NOT_FOUND" 

def get_error_response(code: str, message: str):
    return {"error": {"code": code, "message": message}}

@app.post("/team/add", tags=["Teams"])
def create_team(team: schemas.Team, db: Session = Depends(get_db)):
    existing_team = db.query(models.Team).filter(models.Team.team_name == team.team_name).first()
    if existing_team:
        raise HTTPException(status_code=400, detail=get_error_response(
            ErrorCode.TEAM_EXISTS, f"Team '{team.team_name}' already exists"
        ))
    
    db_team = models.Team(team_name=team.team_name)
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    
    members_response = []
    for member in team.members:
        existing_user = db.query(models.User).filter(models.User.user_id == member.user_id).first()
        if existing_user:
            existing_user.username = member.username
            existing_user.is_active = member.is_active
            existing_user.team_id = db_team.id
        else:
            db_user = models.User(
                user_id=member.user_id,
                username=member.username,
                is_active=member.is_active,
                team_id=db_team.id
            )
            db.add(db_user)
        
        members_response.append({
            "user_id": member.user_id,
            "username": member.username,
            "is_active": member.is_active
        })
    
    db.commit()
    
    return {
        "team": {
            "team_name": team.team_name,
            "members": members_response
        }
    }

@app.get("/team/get", tags=["Teams"])
def get_team(team_name: str, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.team_name == team_name).first()
    if not team:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"Team '{team_name}' not found"
        ))

    members = []
    for user in team.users:
        members.append({
            "user_id": user.user_id,
            "username": user.username,
            "is_active": user.is_active
        })
    
    return {
        "team_name": team_name,
        "members": members
    }

@app.post("/users/setIsActive", tags=["Users"])
def set_user_active(request: schemas.SetActiveRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.user_id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"User '{request.user_id}' not found"
        ))
    
    user.is_active = request.is_active
    db.commit()
    db.refresh(user)

    return {
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "team_name": user.team.team_name,
            "is_active": user.is_active
        }
    }

@app.get("/users/getReview", tags=["Users"])
def get_user_review(user_id: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"User '{user_id}' not found"
        ))
    
    pull_requests = []
    for review in user.reviews:
        pr = review.pull_request
        pull_requests.append({
            "pull_request_id": pr.pull_request_id,
            "pull_request_name": pr.pull_request_name,
            "author_id": pr.author.user_id,
            "status": pr.status
        })

    return {
        "user_id": user_id,
        "pull_requests": pull_requests
    }

@app.post("/pullRequest/create", tags=["PullRequests"])
def create_pull_request(request: schemas.CreatePRRequest, db: Session = Depends(get_db)):
    existing_pr = db.query(models.PullRequest).filter(models.PullRequest.pull_request_id == request.pull_request_id).first()
    if existing_pr:
        raise HTTPException(status_code=409, detail=get_error_response(
            ErrorCode.PR_EXISTS, f"PR '{request.pull_request_id}' already exists" 
        ))
    
    author = db.query(models.User).filter(models.User.user_id == request.author_id).first()
    if not author or not author.team_id:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"Author '{request.author_id}' not found or not in a team"
        ))
    
    #дефолт не прописан здесь
    db_pr = models.PullRequest(
        pull_request_id=request.pull_request_id,
        title=request.pull_request_name,
        author_id=author.id
    )
    db.add(db_pr)
    db.commit()
    db.refresh(db_pr)

    potential_reviewers = db.query(models.User).filter(
        and_(
            models.User.team_id == author.team_id,
            models.User.is_active == True,
            models.User.id != author.id
        )
    ).all()

    num_reviewers = min(2, len(potential_reviewers))
    selected_reviewers = []
    if num_reviewers > 0:
        selected_reviewers = random.sample(potential_reviewers, num_reviewers)
        
        for reviewer in selected_reviewers:
            db_reviewer = models.PullRequestReviewer(
                pull_request_id=db_pr.id,
                user_id=reviewer.id
            )
            db.add(db_reviewer)
        
        db.commit()
        db.refresh(db_pr)
    
    reviewer_ids = [reviewer.reviewer.user_id for reviewer in db_pr.reviewers]

    return {
        "pr": {
            "pull_request_id": db_pr.pull_request_id,
            "pull_request_name": db_pr.title,
            "author_id": request.author_id,
            "status": db_pr.status,
            "assigned_reviewers": reviewer_ids,
            "createdAt": db_pr.created_at
        }
    }

@app.post("/pullRequest/merge", tags=["PullRequests"])
def merge_pull_request(request: schemas.MergePRRequest,  db: Session = Depends(get_db)):
    pull_request = db.query(models.PullRequest).filter(models.PullRequest.pull_request_id == request.pull_request_id).first()
    if not pull_request:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"Pull Request '{request.pull_request_id}' not found"
        ))

    if pull_request.status != "MERGED":
        pull_request.status = "MERGED"
        pull_request.merged_at = datetime.utcnow()
        db.commit()
    
    db.refresh(pull_request)

    reviewer_ids = [reviewer.reviewer.user_id for reviewer in pull_request.reviewers]

    return {
        "pr": {
            "pull_request_id": pull_request.pull_request_id,
            "pull_request_name": pull_request.title,
            "author_id": pull_request.author.user_id,
            "status": pull_request.status,
            "assigned_reviewers": reviewer_ids,
            "createdAt": pull_request.created_at,
            "mergedAt": pull_request.merged_at
        }
    }

@app.post("/pullRequest/reassign", tags=["PullRequests"])
def reassign_reviewer(request: schemas.ReassignRequest, db: Session = Depends(get_db)):
    pr = db.query(models.PullRequest).filter(
        models.PullRequest.pull_request_id == request.pull_request_id
    ).first()
    
    if not pr:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"PR '{request.pull_request_id}' not found"
        ))
    
    if pr.status == "MERGED":
        raise HTTPException(status_code=409, detail=get_error_response(
            ErrorCode.PR_MERGED, "Cannot reassign reviewers for merged PR"
        ))
    
    old_reviewer_user = db.query(models.User).filter(
        models.User.user_id == request.old_reviewer_id
    ).first()
    
    if not old_reviewer_user:
        raise HTTPException(status_code=404, detail=get_error_response(
            ErrorCode.NOT_FOUND, f"Reviewer '{request.old_reviewer_id}' not found"
        ))
    
    old_review_assignment = db.query(models.PullRequestReviewer).filter(
        and_(
            models.PullRequestReviewer.pull_request_id == pr.id,
            models.PullRequestReviewer.user_id == old_reviewer_user.id
        )
    ).first()
    
    if not old_review_assignment:
        raise HTTPException(status_code=409, detail=get_error_response(
            ErrorCode.NOT_ASSIGNED, "Reviewer is not assigned to this PR"
        ))
    
    candidates = db.query(models.User).filter(
        and_(
            models.User.team_id == old_reviewer_user.team_id,
            models.User.is_active == True,
            models.User.id != old_reviewer_user.id,
            models.User.id != pr.author_id
        )
    ).all()
    
    existing_reviewer_ids = [r.user_id for r in pr.reviewers]
    available_candidates = [c for c in candidates if c.id not in existing_reviewer_ids]
    
    if not available_candidates:
        raise HTTPException(status_code=409, detail=get_error_response(
            ErrorCode.NO_CANDIDATE, "No active replacement candidate in team"
        ))
    
    new_reviewer = random.choice(available_candidates)
    
    db.delete(old_review_assignment)
    
    new_review_assignment = models.PullRequestReviewer(
        pull_request_id=pr.id,
        user_id=new_reviewer.id
    )
    db.add(new_review_assignment)
    db.commit()
    db.refresh(pr)
    
    reviewer_ids = [reviewer.reviewer.user_id for reviewer in pr.reviewers]
    
    return {
        "pr": {
            "pull_request_id": pr.pull_request_id,
            "pull_request_name": pr.title,
            "author_id": pr.author.user_id,
            "status": pr.status,
            "assigned_reviewers": reviewer_ids,
            "createdAt": pr.created_at
        },
        "replaced_by": new_reviewer.user_id
    }

@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}




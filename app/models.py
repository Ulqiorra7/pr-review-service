from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint, Boolean, UniqueConstraint, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True)
    team_name = Column(String(100), nullable=False, unique=True, index=True) 
    
    users = relationship("User", back_populates="team")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    user_id = Column(String(100), unique=True, nullable=False)  
    username = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="SET NULL"))  

    team = relationship("Team", back_populates="users")
    authored_prs = relationship("PullRequest", back_populates="author", foreign_keys="PullRequest.author_id") 
    reviews = relationship("PullRequestReviewer", back_populates="reviewer")  

    __table_args__ = (
        Index('idx_user_team_active', 'team_id', 'is_active'),
    )

class PullRequest(Base):  
    __tablename__ = "pull_requests"

    id = Column(Integer, primary_key=True)
    pull_request_id = Column(String(100), unique=True, nullable=False)  
    title = Column(String(100), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(10), nullable=False, default='OPEN')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    merged_at = Column(DateTime(timezone=True), nullable=True)

    author = relationship("User", back_populates="authored_prs", foreign_keys=[author_id])
    reviewers = relationship("PullRequestReviewer", back_populates="pull_request")  

    __table_args__ = (
        CheckConstraint("status IN ('OPEN', 'MERGED')", name='check_status_values'),
        Index('idx_pr_author_status', 'author_id', 'status'),
    )

class PullRequestReviewer(Base):  
    __tablename__ = "pull_request_reviewers"  

    id = Column(Integer, primary_key=True)
    pull_request_id = Column(Integer, ForeignKey("pull_requests.id", ondelete="CASCADE"))  
    user_id = Column(Integer, ForeignKey("users.id"))

    pull_request = relationship("PullRequest", back_populates="reviewers")  
    reviewer = relationship("User", back_populates="reviews")

    __table_args__ = (
        UniqueConstraint('pull_request_id', 'user_id', name='uniq_pr_reviewer'), 
        Index('idx_find_reviewer', 'user_id', 'pull_request_id'),
    )
CREATE DATABASE IF NOT EXISTS pr_review_db;
\c pr_review_db;

CREATE TABLE teams (
    id SERIAL PRIMARY KEY,
    team_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,
    username VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL
);

CREATE TABLE pull_requests (
    id SERIAL PRIMARY KEY,
    pull_request_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(100) NOT NULL,
    author_id INTEGER REFERENCES users(id),
    status VARCHAR(10) NOT NULL CHECK (status IN ('OPEN', 'MERGED')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    merged_at TIMESTAMP NULL
);

CREATE TABLE pull_request_reviewers (
    id SERIAL PRIMARY KEY,
    pull_request_id INTEGER REFERENCES pull_requests(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id),
    UNIQUE(pull_request_id, user_id)
);

CREATE INDEX idx_user_active ON users(is_active);
CREATE INDEX idx_team_name ON teams(team_name);
CREATE INDEX idx_pr_author_status ON pull_requests(author_id, status);
CREATE INDEX idx_user_team_active ON users(team_id, is_active);
CREATE INDEX idx_find_reviewer ON pull_request_reviewers(user_id, pull_request_id);
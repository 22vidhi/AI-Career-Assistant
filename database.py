from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./jobs.db"

Base = declarative_base()

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    title = Column(String)
    company = Column(String)
    location = Column(String)
    description = Column(Text)
    match_score = Column(Float, default=0.0)
    skill_score = Column(Float, default=0.0)
    role_score = Column(Float, default=0.0)
    experience_score = Column(Float, default=0.0)
    location_score = Column(Float, default=0.0)
    status = Column(String, default="found")  # found, saved, ignored, auto_saved
    apply_link = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserProfile(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String)
    role = Column(String)
    location = Column(String)
    experience_years = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    agent_last_run = Column(DateTime)
    preferred_queries = Column(Text, default="")  # comma-separated fallback queries

class UserActivity(Base):
    """Tracks all user interactions for personalization learning"""
    __tablename__ = "user_activity"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, index=True)
    action = Column(String)        # bookmark, ignore, apply, view
    job_title = Column(String)
    job_skills = Column(Text)      # comma-separated skills in that job
    match_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

class SkillGap(Base):
    """Aggregated skill gap across all viewed/searched jobs"""
    __tablename__ = "skill_gaps"
    id = Column(Integer, primary_key=True, index=True)
    skill = Column(String, unique=True, index=True)
    missing_count = Column(Integer, default=0)   # how often this skill was missing
    demand_count = Column(Integer, default=0)    # how often this skill appeared in jobs
    last_seen = Column(DateTime, default=datetime.utcnow)

class Notification(Base):
    """Smart notifications from the AI agent"""
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text)
    notif_type = Column(String)   # high_match, skill_gap, query_change, course_suggest
    job_id = Column(String, nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

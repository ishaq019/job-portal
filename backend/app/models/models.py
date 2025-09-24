from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid

class User(Base):
    """User model for job seekers and employers."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    user_type = Column(String, nullable=False)  # 'jobseeker' or 'employer'
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    phone = Column(String, nullable=True)
    location = Column(String, nullable=True)
    profile_picture = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    skills = Column(JSON, nullable=True)  # For job seekers
    experience_years = Column(Integer, nullable=True)  # For job seekers
    company_name = Column(String, nullable=True)  # For employers
    company_size = Column(String, nullable=True)  # For employers
    industry = Column(String, nullable=True)  # For employers
    website = Column(String, nullable=True)  # For employers
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    job_applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    posted_jobs = relationship("Job", back_populates="employer", cascade="all, delete-orphan")
    career_assessments = relationship("CareerAssessment", back_populates="user", cascade="all, delete-orphan")

class Job(Base):
    """Job posting model."""
    
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    requirements = Column(Text, nullable=False)
    responsibilities = Column(Text, nullable=False)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    salary_currency = Column(String, default="USD")
    location = Column(String, nullable=False)
    job_type = Column(String, nullable=False)  # 'full-time', 'part-time', 'contract', 'remote'
    experience_level = Column(String, nullable=False)  # 'entry', 'mid', 'senior', 'executive'
    department = Column(String, nullable=True)
    skills_required = Column(JSON, nullable=True)
    benefits = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    application_deadline = Column(DateTime(timezone=True), nullable=True)
    employer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    views_count = Column(Integer, default=0)
    applications_count = Column(Integer, default=0)
    
    # Relationships
    employer = relationship("User", back_populates="posted_jobs")
    applications = relationship("JobApplication", back_populates="job", cascade="all, delete-orphan")

class Resume(Base):
    """Resume model for file storage and analysis."""
    
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=True)
    skills_extracted = Column(JSON, nullable=True)
    experience_extracted = Column(JSON, nullable=True)
    education_extracted = Column(JSON, nullable=True)
    ats_score = Column(Float, nullable=True)  # type: ignore
    analysis_result = Column(JSON, nullable=True)
    is_primary = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="resumes")

class JobApplication(Base):
    """Job application model."""
    
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    status = Column(String, default="pending")  # 'pending', 'reviewed', 'interview', 'rejected', 'accepted'
    cover_letter = Column(Text, nullable=True)
    ai_match_score = Column(Float, nullable=True)  # type: ignore
    ai_analysis = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)  # Employer notes
    interview_date = Column(DateTime(timezone=True), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=True)
    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="job_applications")
    job = relationship("Job", back_populates="applications")
    resume = relationship("Resume")

class CareerAssessment(Base):
    """Career counseling assessment model."""
    
    __tablename__ = "career_assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    assessment_type = Column(String, nullable=False)  # 'skills', 'personality', 'interests', 'complete'
    questions_data = Column(JSON, nullable=False)
    responses_data = Column(JSON, nullable=False)
    results = Column(JSON, nullable=True)
    career_recommendations = Column(JSON, nullable=True)
    skill_gaps = Column(JSON, nullable=True)
    learning_paths = Column(JSON, nullable=True)
    completed = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="career_assessments")

class MLModel(Base):
    """ML model metadata storage."""
    
    __tablename__ = "ml_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    version = Column(String, nullable=False)
    model_type = Column(String, nullable=False)  # 'resume_analyzer', 'job_matcher', 'career_advisor'
    file_path = Column(String, nullable=False)
    accuracy = Column(Float, nullable=True)  # type: ignore
    training_data_size = Column(Integer, nullable=True)
    features = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ActivityLog(Base):
    """User activity logging."""
    
    __tablename__ = "activity_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource_type = Column(String, nullable=True)  # 'job', 'resume', 'application'
    resource_id = Column(Integer, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    additional_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Import all models for Base.metadata
__all__ = ["User", "Job", "Resume", "JobApplication", "CareerAssessment", "MLModel", "ActivityLog"]

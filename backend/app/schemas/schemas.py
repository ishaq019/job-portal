from pydantic import BaseModel, EmailStr, field_validator, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class UserType(str, Enum):
    JOBSEEKER = "jobseeker"
    EMPLOYER = "employer"

class JobType(str, Enum):
    FULL_TIME = "full-time"
    PART_TIME = "part-time"
    CONTRACT = "contract"
    REMOTE = "remote"

class ExperienceLevel(str, Enum):
    ENTRY = "entry"
    MID = "mid"
    SENIOR = "senior"
    EXECUTIVE = "executive"

class ApplicationStatus(str, Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    ACCEPTED = "accepted"

# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# User schemas
class UserBase(BaseSchema):
    email: EmailStr
    username: str
    full_name: str
    user_type: UserType
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None

class UserCreate(UserBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

class UserUpdate(BaseSchema):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: Optional[int] = None
    company_name: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    website: Optional[str] = None

class UserResponse(UserBase):
    id: int
    uuid: str
    is_active: bool
    is_verified: bool
    profile_picture: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: Optional[int] = None
    company_name: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    website: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

class UserLogin(BaseSchema):
    email: EmailStr
    password: str
    user_type: UserType

# Token schemas
class Token(BaseSchema):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseSchema):
    username: Optional[str] = None

# Password reset schemas
class PasswordResetRequest(BaseSchema):
    email: EmailStr

class PasswordResetConfirm(BaseSchema):
    token: str
    new_password: str

    @field_validator('new_password')
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

# Job schemas
class JobBase(BaseSchema):
    title: str
    description: str
    requirements: str
    responsibilities: str
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: str = "USD"
    location: str
    job_type: JobType
    experience_level: ExperienceLevel
    department: Optional[str] = None
    skills_required: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    application_deadline: Optional[datetime] = None

class JobCreate(JobBase):
    pass

class JobUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    location: Optional[str] = None
    job_type: Optional[JobType] = None
    experience_level: Optional[ExperienceLevel] = None
    department: Optional[str] = None
    skills_required: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    is_active: Optional[bool] = None
    application_deadline: Optional[datetime] = None

class JobResponse(JobBase):
    id: int
    uuid: str
    is_active: bool
    employer_id: int
    employer: Optional[UserResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    views_count: int
    applications_count: int

# Job match scoring
class JobMatchScore(BaseSchema):
    job_id: int
    match_score: float

class JobMatchScoresResponse(BaseSchema):
    resume_id: int
    results: List[JobMatchScore]

# Resume schemas
class ResumeBase(BaseSchema):
    filename: str
    is_primary: bool = False

class ResumeUpload(BaseSchema):
    is_primary: bool = False

class ResumeResponse(ResumeBase):
    id: int
    uuid: str
    file_path: str
    file_size: int
    file_type: str
    extracted_text: Optional[str] = None
    skills_extracted: Optional[List[str]] = None
    experience_extracted: Optional[Dict[str, Any]] = None
    education_extracted: Optional[Dict[str, Any]] = None
    ats_score: Optional[float] = None
    analysis_result: Optional[Dict[str, Any]] = None
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

class ResumeAnalysis(BaseSchema):
    score: float | None = None
    strengths: List[str] | None = None
    improvements: List[str] | None = None
    keywords: Dict[str, List[str]] | None = None
    ats_compatibility: float | None = None
    suggestions: List[str] | None = None
    # Extended dynamic fields
    missing_high_value_skills: Optional[List[str]] = None
    skills_found: Optional[List[str]] = None
    word_count: Optional[int] = None
    weighted_skill_score: Optional[float] = None
    # New detailed sub-scores (optional for backward compatibility)
    overall_score: Optional[float] = None  # explicit overall score
    ats_score: Optional[float] = None      # duplicate clarity vs ats_compatibility
    skill_score: Optional[float] = None
    action_score: Optional[float] = None
    metrics_score: Optional[float] = None
    structure_score: Optional[float] = None
    length_score: Optional[float] = None
    sections_detected: Optional[Dict[str, bool]] = None  # if debug requested

class ResumeTextInput(BaseModel):
    text: str
    debug: bool = False

# Job Application schemas
class JobApplicationBase(BaseSchema):
    cover_letter: Optional[str] = None

class JobApplicationCreate(JobApplicationBase):
    job_id: int
    resume_id: Optional[int] = None

class JobApplicationUpdate(BaseSchema):
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None

class JobApplicationResponse(JobApplicationBase):
    id: int
    uuid: str
    status: ApplicationStatus
    ai_match_score: Optional[float] = None
    ai_analysis: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None
    user_id: int
    job_id: int
    resume_id: Optional[int] = None
    job: Optional[JobResponse] = None
    user: Optional[UserResponse] = None
    resume: Optional[ResumeResponse] = None
    applied_at: datetime
    updated_at: Optional[datetime] = None

# Career Assessment schemas
class CareerAssessmentBase(BaseSchema):
    assessment_type: str
    questions_data: Dict[str, Any]
    responses_data: Dict[str, Any]

class CareerAssessmentCreate(CareerAssessmentBase):
    pass

class CareerAssessmentUpdate(BaseSchema):
    responses_data: Optional[Dict[str, Any]] = None
    completed: Optional[bool] = None

class CareerAssessmentResponse(CareerAssessmentBase):
    id: int
    uuid: str
    results: Optional[Dict[str, Any]] = None
    career_recommendations: Optional[Dict[str, Any]] = None
    skill_gaps: Optional[Dict[str, Any]] = None
    learning_paths: Optional[Dict[str, Any]] = None
    completed: bool
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

# Search and Filter schemas
class JobSearchParams(BaseSchema):
    query: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[JobType] = None
    experience_level: Optional[ExperienceLevel] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    skills: Optional[List[str]] = None
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)

class CareerRecommendation(BaseSchema):
    title: str
    match_percentage: float
    description: str
    required_skills: List[str]
    missing_skills: List[str]
    salary_range: Dict[str, int]
    job_growth: str
    learning_path: List[str]

class SkillAnalysis(BaseSchema):
    present_skills: List[str]
    missing_skills: List[str]
    skill_gaps: List[str]
    improvement_suggestions: List[str]

# Dashboard schemas
class DashboardStats(BaseSchema):
    total_applications: int
    pending_applications: int
    interviews_scheduled: int
    profile_views: int
    resume_score: Optional[float] = None
    recent_activity: List[Dict[str, Any]]

class EmployerDashboardStats(BaseSchema):
    active_jobs: int
    total_applicants: int
    pending_reviews: int
    interviews_scheduled: int
    recent_applications: List[JobApplicationResponse]

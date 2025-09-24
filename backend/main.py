from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

import logging
from contextlib import asynccontextmanager

# Import routers
from app.routers import auth, users, jobs, resumes, career, employers, applications, screening, assistant
from app.database import engine, SessionLocal
from app.models import Base
from app.core.config import settings
from sqlalchemy.orm import Session
from app.models.models import Job, User

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    logger.info("Starting up TalentForge Job Portal...")
    
    # Create database tables
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    # Initialize ML models
    # ML models will be loaded on-demand when needed
    logger.info("ML models will be initialized on first use")
    # Create upload directories
    os.makedirs("uploads/resumes", exist_ok=True)
    os.makedirs("uploads/company_logos", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("ml_models", exist_ok=True)
    
    logger.info("Application startup complete")

    # Seed sample jobs if empty
    try:
        db: Session = SessionLocal()
        job_count = db.query(Job).count()
        if job_count == 0:
            logger.info("Seeding sample jobs...")
            # Ensure at least one employer exists or create a placeholder employer
            employer = db.query(User).filter(User.user_type == 'employer').first()
            if not employer:
                from app.core.security import get_password_hash
                employer = User(
                    email="employer@talentforge.demo",
                    username="demo_employer",
                    full_name="Demo Employer",
                    hashed_password=get_password_hash("Password123!"),
                    user_type="employer"
                )
                db.add(employer)
                db.commit()
                db.refresh(employer)
            sample_jobs = [
                Job(
                    title="Senior Backend Engineer",
                    description="Build scalable APIs in Python/FastAPI.",
                    requirements="5+ years Python, SQL, Docker",
                    responsibilities="Design, implement, optimize backend services",
                    salary_min=120000,
                    salary_max=150000,
                    location="Remote",
                    job_type="full-time",
                    experience_level="senior",
                    employer_id=employer.id
                ),
                Job(
                    title="Frontend React Developer",
                    description="Create performant React interfaces with accessibility & testing.",
                    requirements="3+ years React, Tailwind, Testing Library",
                    responsibilities="Implement UI components, collaborate with design, optimize performance",
                    salary_min=90000,
                    salary_max=115000,
                    location="New York, NY",
                    job_type="full-time",
                    experience_level="mid",
                    employer_id=employer.id
                ),
                Job(
                    title="Data Analyst",
                    description="Analyze product metrics and build dashboards.",
                    requirements="SQL, Python, BI tools, statistics",
                    responsibilities="Data extraction, reporting, stakeholder communication",
                    salary_min=70000,
                    salary_max=95000,
                    location="Austin, TX",
                    job_type="full-time",
                    experience_level="entry",
                    employer_id=employer.id
                ),
                Job(
                    title="Machine Learning Engineer",
                    description="Deploy NLP & recommendation models.",
                    requirements="Python, ML, MLOps, Docker, cloud",
                    responsibilities="Model training, evaluation, deployment",
                    salary_min=130000,
                    salary_max=165000,
                    location="Remote",
                    job_type="full-time",
                    experience_level="senior",
                    employer_id=employer.id
                )
            ]
            db.add_all(sample_jobs)
            db.commit()
            logger.info("Seeded %d sample jobs", len(sample_jobs))
        db.close()
    except Exception as e:
        logger.error(f"Failed seeding jobs: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down TalentForge Job Portal...")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered job portal with resume screening and career counseling",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list + ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5175", "http://127.0.0.1:5175"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs"])
app.include_router(resumes.router, prefix="/api/resumes", tags=["Resume Analysis"])
app.include_router(career.router, prefix="/api/career", tags=["Career Counseling"])
app.include_router(employers.router, prefix="/api/employers", tags=["Employers"])
app.include_router(applications.router, prefix="/api/applications", tags=["Applications"])
app.include_router(screening.router, prefix="/api/screening", tags=["BERT Resume Screening"])
app.include_router(assistant.router, prefix="/api/assistant", tags=["AI Career Assistant"])

@app.get("/")
async def root():
    """Root endpoint."""
    return {
    "message": "Welcome to TalentForge Job Portal API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check database connection
        db = SessionLocal()
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db.close()
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "healthy",
        "database": db_status,
        "version": settings.APP_VERSION
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )

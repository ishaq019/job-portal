from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database import get_db
from app.schemas.schemas import JobApplicationCreate, JobApplicationResponse, JobApplicationUpdate
from app.models.models import JobApplication, Job, User, ActivityLog
from app.core.security import get_current_user

router = APIRouter()

@router.post("/", response_model=JobApplicationResponse)
async def create_application(
    application: JobApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new job application."""
    # Check if job exists
    job = db.query(Job).filter(Job.id == application.job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Check if user already applied for this job
    existing_application = db.query(JobApplication).filter(
        JobApplication.job_id == application.job_id,
        JobApplication.user_id == current_user.id
    ).first()
    
    if existing_application:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already applied for this job"
        )
    
    # Require resume
    if not application.resume_id:
        raise HTTPException(status_code=400, detail="A resume_id is required to apply")
    from app.models.models import Resume
    resume = db.query(Resume).filter(Resume.id == application.resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    # Compute AI match score
    ai_score: float | None = None
    try:
        from app.ml.job_matcher import get_job_matcher
        matcher = get_job_matcher()
        text = str(resume.extracted_text or "")
        job_parts = [str(getattr(job, 'description', '') or ''), str(getattr(job, 'requirements', '') or ''), str(getattr(job, 'responsibilities', '') or '')]
        job_text = " ".join(p for p in job_parts if p)
        score = matcher.match_resume_to_job(text, job_text)
        ai_score = score  # score is already a float
    except Exception:
        pass
    # Create new application
    db_application = JobApplication(
        job_id=application.job_id,
        user_id=current_user.id,
        cover_letter=application.cover_letter,
        resume_id=application.resume_id,
        status="pending",
        ai_match_score=ai_score
    )
    
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    # Log activity
    try:
        db.add(ActivityLog(user_id=current_user.id, action="apply", resource_type="application", resource_id=db_application.id))
        db.commit()
    except Exception:
        db.rollback()
    
    return db_application

@router.get("/", response_model=List[JobApplicationResponse])
async def get_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all applications for the current user."""
    applications = db.query(JobApplication).filter(
        JobApplication.user_id == current_user.id
    ).all()
    
    return applications

@router.get("/{application_id}", response_model=JobApplicationResponse)
async def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific application."""
    application = db.query(JobApplication).filter(
        JobApplication.id == application_id,
        JobApplication.user_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    return application

@router.put("/{application_id}", response_model=JobApplicationResponse)
async def update_application(
    application_id: int,
    application_update: JobApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an application."""
    application = db.query(JobApplication).filter(
        JobApplication.id == application_id,
        JobApplication.user_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Update fields using the update method
    update_data: dict[str, object] = {}
    if application_update.status is not None:
        update_data["status"] = str(application_update.status.value)
    if application_update.notes is not None:
        update_data["notes"] = application_update.notes
    if application_update.interview_date is not None:
        update_data["interview_date"] = application_update.interview_date
    if update_data:
        # Use setattr to update application fields directly
        for field, value in update_data.items():
            setattr(application, field, value)
    db.commit()
    db.refresh(application)
    try:
        db.add(ActivityLog(user_id=current_user.id, action="update_application", resource_type="application", resource_id=application.id))
        db.commit()
    except Exception:
        db.rollback()
    return application

@router.delete("/{application_id}")
async def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an application."""
    application = db.query(JobApplication).filter(
        JobApplication.id == application_id,
        JobApplication.user_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    db.delete(application)
    db.commit()
    try:
        db.add(ActivityLog(user_id=current_user.id, action="delete_application", resource_type="application", resource_id=application.id))
        db.commit()
    except Exception:
        db.rollback()
    
    return {"message": "Application deleted successfully"}

# Employer endpoints
@router.get("/job/{job_id}", response_model=List[JobApplicationResponse])
async def get_job_applications(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all applications for a specific job (employer only)."""
    # Check if the job belongs to the current user (employer)
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.employer_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or you don't have permission to view applications"
        )
    
    applications = db.query(JobApplication).filter(
        JobApplication.job_id == job_id
    ).all()
    
    return applications

@router.put("/job/{job_id}/application/{application_id}/status")
async def update_application_status(
    job_id: int,
    application_id: int,
    status_update: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Update application status (employer only)."""
    # Check if the job belongs to the current user (employer)
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.employer_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or you don't have permission"
        )
    
    # Get the application
    application = db.query(JobApplication).filter(
        JobApplication.id == application_id,
        JobApplication.job_id == job_id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Update status
    new_status = status_update.get("status")
    if new_status not in ["pending", "reviewed", "accepted", "rejected"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Must be one of: pending, reviewed, accepted, rejected"
        )
    
    # Use update method instead of direct assignment
    db.query(JobApplication).filter(JobApplication.id == application_id).update({"status": new_status})
    db.commit()
    db.refresh(application)
    try:
        db.add(ActivityLog(user_id=current_user.id, action="employer_update_application_status", resource_type="application", resource_id=application.id))
        db.commit()
    except Exception:
        db.rollback()
    
    return {"message": f"Application status updated to {new_status}", "application": application}

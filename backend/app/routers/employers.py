from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.database import get_db
from app.schemas.schemas import UserResponse, EmployerDashboardStats
from app.models.models import User, Job, JobApplication
from app.core.security import get_current_user

router = APIRouter()

@router.get("/dashboard", response_model=EmployerDashboardStats)
async def get_employer_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get employer dashboard statistics."""
    # Verify user is an employer
    if str(current_user.user_type) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employer account required."
        )
    
    # Get statistics
    active_jobs = db.query(Job).filter(
        Job.employer_id == current_user.id,
        Job.is_active == True
    ).count()
    
    total_applicants = db.query(JobApplication).join(Job).filter(
        Job.employer_id == current_user.id
    ).count()
    
    pending_reviews = db.query(JobApplication).join(Job).filter(
        Job.employer_id == current_user.id,
        JobApplication.status == "pending"
    ).count()
    
    interviews_scheduled = db.query(JobApplication).join(Job).filter(
        Job.employer_id == current_user.id,
        JobApplication.status == "interview"
    ).count()
    
    # Get recent applications
    recent_applications = db.query(JobApplication).join(Job).filter(
        Job.employer_id == current_user.id
    ).order_by(JobApplication.applied_at.desc()).limit(5).all()
    
    return EmployerDashboardStats(
        active_jobs=active_jobs,
        total_applicants=total_applicants,
        pending_reviews=pending_reviews,
        interviews_scheduled=interviews_scheduled,
        recent_applications=recent_applications  # type: ignore
    )

from typing import Any, Dict
@router.get("/jobs", response_model=List[Dict[str, Any]])
async def get_employer_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """Get all jobs posted by the employer."""
    if str(current_user.user_type) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employer account required."
        )
    
    jobs = db.query(Job).filter(Job.employer_id == current_user.id).all()
    
    # Convert to dict format with application counts
    job_list: List[Dict[str, Any]] = []
    for job in jobs:
        applications_count = db.query(JobApplication).filter(
            JobApplication.job_id == job.id
        ).count()
        
        job_list.append({
            "id": job.id,
            "title": job.title,
            "location": job.location,
            "job_type": job.job_type,
            "is_active": job.is_active,
            "applications_count": applications_count,
            "created_at": job.created_at,
            "views_count": job.views_count
        })
    
    return job_list

@router.get("/candidates", response_model=List[Dict[str, Any]])
async def get_candidates(
    job_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """Get candidates who applied to employer's jobs."""
    if str(current_user.user_type) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employer account required."
        )
    
    query = db.query(JobApplication).join(Job).filter(
        Job.employer_id == current_user.id
    )
    
    if job_id:
        # Verify job belongs to this employer
        job = db.query(Job).filter(
            Job.id == job_id,
            Job.employer_id == current_user.id
        ).first()
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        query = query.filter(JobApplication.job_id == job_id)
    
    applications = query.all()
    
    candidates: List[Dict[str, Any]] = []
    for app in applications:
        user = db.query(User).filter(User.id == app.user_id).first()
        if user:
            candidates.append({
                "application_id": app.id,
                "user_id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "location": user.location,
                "skills": user.skills,
                "experience_years": user.experience_years,
                "status": app.status,
                "applied_at": app.applied_at,
                "job_title": app.job.title if app.job else None
            })
    
    return candidates

@router.put("/application/{application_id}/status")
async def update_candidate_status(
    application_id: int,
    status_data: dict[str, object],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update application status for a candidate."""
    if str(current_user.user_type) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employer account required."
        )
    
    # Get application and verify it belongs to employer's job
    application = db.query(JobApplication).join(Job).filter(
        JobApplication.id == application_id,
        Job.employer_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    new_status = status_data.get("status")
    notes = status_data.get("notes", "")
    
    if new_status not in ["pending", "reviewed", "interview", "accepted", "rejected"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )
    
    # Update application
    from sqlalchemy import text
    db.execute(
        text("UPDATE job_applications SET status = :status, notes = :notes WHERE id = :id"),
        {"status": new_status, "notes": notes, "id": application_id}
    )
    db.commit()
    
    return {"message": "Application status updated successfully"}

@router.get("/profile", response_model=UserResponse)
async def get_employer_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get employer profile."""
    if str(current_user.user_type) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employer account required."
        )
    
    return current_user

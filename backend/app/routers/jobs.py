from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.schemas.schemas import JobCreate, JobResponse, JobUpdate, JobMatchScoresResponse, JobMatchScore
from app.core.security import get_current_employer, get_current_user
from app.database import get_db
from app.models.models import Job, ActivityLog, Resume, User
from typing import List
from app.ml.job_matcher import get_job_matcher

router = APIRouter()

@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    job: JobCreate,
    current_employer: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """Create a new job posting."""
    new_job = Job(
        title=job.title,
        description=job.description,
        requirements=job.requirements,
        responsibilities=job.responsibilities,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        location=job.location,
        job_type=(job.job_type.value if hasattr(job.job_type, 'value') else str(job.job_type)),
        experience_level=(job.experience_level.value if hasattr(job.experience_level, 'value') else str(job.experience_level)),
        department=job.department,
        skills_required=job.skills_required,
        benefits=job.benefits,
        application_deadline=job.application_deadline,
        employer_id=current_employer.id
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/", response_model=List[JobResponse])
def list_jobs(
    db: Session = Depends(get_db)
):
    """List all job postings."""
    return db.query(Job).filter(Job.is_active == True).all()

@router.get("/match/scores", response_model=JobMatchScoresResponse)
def get_job_match_scores(
    resume_id: int = Query(..., description="ID of the resume to match against jobs"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Return match scores for all active jobs for a given resume."""
    # Fetch resume and ensure ownership
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    matcher = get_job_matcher()
    # Simple check since our new matcher is always ready
    if not matcher.is_fitted():
        raise HTTPException(status_code=503, detail="Matcher not initialized")

    jobs = db.query(Job).filter(Job.is_active == True).all()
    results: List[JobMatchScore] = []
    resume_text = resume.extracted_text or ""
    for job in jobs:  # type: ignore[assignment]
        desc = getattr(job, 'description', '') or ''
        req = getattr(job, 'requirements', '') or ''
        resp = getattr(job, 'responsibilities', '') or ''
        job_text = " \n ".join([str(desc), str(req), str(resp)])
        try:
            score = matcher.calculate_match_score(str(resume_text), job_text)
        except Exception:
            score = 0.0
        job_id_val = getattr(job, 'id')  # type: ignore[attr-defined]
        try:
            job_id_int = int(job_id_val)  # type: ignore[arg-type]
        except Exception:
            continue
        results.append(JobMatchScore(job_id=job_id_int, match_score=round(score, 2)))  # type: ignore[arg-type]

    # Sort descending by score
    results.sort(key=lambda r: r.match_score, reverse=True)
    return JobMatchScoresResponse(resume_id=resume_id, results=results)

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve a single job by ID."""
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    # Increment views count best-effort
    try:
        from sqlalchemy import text
        db.execute(text("UPDATE jobs SET views_count = COALESCE(views_count,0)+1 WHERE id = :id"), {"id": job_id})
        db.add(ActivityLog(user_id=getattr(job, 'employer_id', None), action="job_view", resource_type="job", resource_id=job_id))
        db.commit()
        db.refresh(job)
    except Exception:
        db.rollback()
    return job

@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_update: JobUpdate,
    current_employer: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """Update a job posting."""
    job = db.query(Job).filter(Job.id == job_id, Job.employer_id == current_employer.id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found."
        )
    for key, value in job_update.model_dump(exclude_unset=True).items():
        # Normalize enum-like values to their underlying string for String columns
        if key in {"job_type", "experience_level"} and hasattr(value, 'value'):
            value = value.value
        setattr(job, key, value)
    db.commit()
    db.refresh(job)
    return job

@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    current_employer: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
):
    """Delete a job posting."""
    job = db.query(Job).filter(Job.id == job_id, Job.employer_id == current_employer.id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found."
        )
    db.delete(job)
    db.commit()

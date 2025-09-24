"""
Resume Screening API endpoints using BERT-based system
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.models import Resume, User, Job
from app.core.security import get_current_user
from app.ml.simple_resume_screener import get_resume_screener

logger = logging.getLogger(__name__)
router = APIRouter()

class ScreeningRequest(BaseModel):
    """Request model for resume screening."""
    job_id: int
    resume_ids: Optional[List[int]] = None  # If not provided, use all user's resumes
    max_candidates: int = 50

class BulkScreeningRequest(BaseModel):
    """Request model for bulk resume screening."""
    job_requirements: Dict[str, Any]
    resumes: List[Dict[str, Any]]

class ScreeningResponse(BaseModel):
    """Response model for screening results."""
    job_id: int
    total_candidates: int
    screened_candidates: List[Dict[str, Any]]
    screening_summary: Dict[str, Any]

@router.post("/screen-candidates", response_model=ScreeningResponse)
async def screen_candidates_for_job(
    request: ScreeningRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Screen candidates for a specific job using BERT-based analysis.
    Only employers can access this endpoint.
    """
    if getattr(current_user, 'user_type', None) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers can screen candidates"
        )
    
    # Get job and verify ownership
    job = db.query(Job).filter(Job.id == request.job_id).first()
    if (job is None) or (job.employer_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or not owned by current user"
        )
    
    try:
        # Get resumes to screen
        if request.resume_ids:
            # Screen specific resumes
            resumes = db.query(Resume).filter(
                Resume.id.in_(request.resume_ids)
            ).limit(request.max_candidates).all()
        else:
            # Screen all available resumes (excluding the employer's own)
            resumes = db.query(Resume).join(User).filter(
                User.id != current_user.id,
                User.user_type == "jobseeker"
            ).limit(request.max_candidates).all()
        
        if not resumes:
            return ScreeningResponse(
                job_id=request.job_id,
                total_candidates=0,
                screened_candidates=[],
                screening_summary={"message": "No resumes found to screen"}
            )
        
        # Prepare resume data for screening
        resume_data: List[Dict[str, Any]] = []
        for resume in resumes:
            resume_dict: Dict[str, Any] = {
                "id": resume.id,
                "user_id": resume.user_id,
                "filename": resume.filename,
                "extracted_text": resume.extracted_text or "",
                "existing_ats_score": getattr(resume, 'ats_score', None),
                "analysis_result": getattr(resume, 'analysis_result', None)
            }
            resume_data.append(resume_dict)
        
        # Prepare job requirements
        job_requirements = {
            "title": job.title,
            "description": job.description,
            "requirements": job.requirements,
            "skills_required": job.skills_required or [],
            "experience_level": job.experience_level,
            "location": job.location,
            "experience_years": _extract_experience_years(str(job.requirements or ""))
        }
        
        # Get screener and perform screening
        screener = get_resume_screener()
        screened_results = await screener.screen_resumes(resume_data, job_requirements)
        
        # Generate screening summary
        summary = _generate_screening_summary(screened_results, job_requirements)
        
        logger.info(f"Screened {len(screened_results)} candidates for job {request.job_id}")
        
        return ScreeningResponse(
            job_id=request.job_id,
            total_candidates=len(screened_results),
            screened_candidates=screened_results,
            screening_summary=summary
        )
        
    except Exception as e:
        logger.error(f"Candidate screening failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Screening failed: {str(e)}"
        )

@router.post("/bulk-screen")
async def bulk_screen_resumes(
    request: BulkScreeningRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Bulk screen resumes against job requirements.
    Can be used for testing or external integrations.
    """
    try:
        screener = get_resume_screener()
        screened_results = await screener.screen_resumes(
            request.resumes, 
            request.job_requirements
        )
        
        summary = _generate_screening_summary(screened_results, request.job_requirements)
        
        return {
            "total_candidates": len(screened_results),
            "screened_candidates": screened_results,
            "screening_summary": summary
        }
        
    except Exception as e:
        logger.error(f"Bulk screening failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Bulk screening failed: {str(e)}"
        )

@router.post("/cluster-candidates")
async def cluster_candidates(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Cluster candidates based on their profiles and screening results.
    """
    if getattr(current_user, 'user_type', None) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers can cluster candidates"
        )
    
    # Verify job ownership
    job = db.query(Job).filter(Job.id == job_id).first()
    if job and job.employer_id != current_user.id:
        job = None
    
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or not owned by current user"
        )
    
    try:
        # This would typically use cached screening results
        # For now, we'll perform a quick screening
        resumes = db.query(Resume).join(User).filter(
            User.id != current_user.id,
            User.user_type == "jobseeker"
        ).limit(20).all()

        if not resumes:
            return {
                "clusters": [],
                "message": "No candidates available for clustering"
            }
        
        # Prepare data and screen
        resume_data: List[Dict[str, Any]] = []
        for r in resumes:
            resume_dict: Dict[str, Any] = {
                "id": r.id,
                "user_id": r.user_id,
                "extracted_text": r.extracted_text or "",
                "existing_ats_score": getattr(r, 'ats_score', None)
            }
            resume_data.append(resume_dict)
        
        job_requirements = {
            "title": job.title,
            "description": job.description,
            "requirements": job.requirements,
            "skills_required": job.skills_required or []
        }
        
        screener = get_resume_screener()
        screened_results = await screener.screen_resumes(resume_data, job_requirements)
        
        # Perform clustering
        clustering_results = screener.cluster_candidates(screened_results)
        
        return clustering_results
        
    except Exception as e:
        logger.error(f"Candidate clustering failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Clustering failed: {str(e)}"
        )

@router.get("/screening-analytics/{job_id}")
async def get_screening_analytics(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get screening analytics for a job.
    """
    if getattr(current_user, 'user_type', None) != "employer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers can view screening analytics"
        )
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if job and job.employer_id != current_user.id:
        job = None
    
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # This would typically pull from cached screening results or database
    # For now, return mock analytics
    return {
        "job_id": job_id,
        "total_applications": job.applications_count,
        "screening_metrics": {
            "highly_recommended": 5,
            "recommended": 12,
            "consider": 8,
            "not_recommended": 15
        },
        "top_skills_found": [
            {"skill": "Python", "frequency": 25},
            {"skill": "JavaScript", "frequency": 20},
            {"skill": "React", "frequency": 18},
            {"skill": "AWS", "frequency": 15}
        ],
        "experience_distribution": {
            "entry": 10,
            "mid": 20,
            "senior": 12,
            "executive": 3
        }
    }

def _extract_experience_years(requirements_text: str) -> int:
    """Extract required years of experience from job requirements."""
    import re
    
    # Look for patterns like "3+ years", "5 years experience", etc.
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:in|with)',
        r'minimum\s+(\d+)\s*(?:years?|yrs?)',
        r'at least\s+(\d+)\s*(?:years?|yrs?)'
    ]
    
    years_found: List[int] = []
    for pattern in patterns:
        matches = re.findall(pattern, requirements_text.lower())
        years_found.extend([int(y) for y in matches if y.isdigit()])
    
    return max(years_found) if years_found else 2  # Default to 2 years

def _generate_screening_summary(screened_results: List[Dict[str, Any]], job_requirements: Dict[str, Any]) -> Dict[str, Any]:
    """Generate summary of screening results."""
    if not screened_results:
        return {"message": "No candidates screened"}
    
    # Count recommendations
    recommendations: Dict[str, int] = {}
    total_score = 0
    skill_matches: List[str] = []
    
    for candidate in screened_results:
        rec = candidate.get('recommendation', 'NOT_RECOMMENDED')
        if isinstance(rec, str):
            recommendations[rec] = recommendations.get(rec, 0) + 1
        
        score = candidate.get('overall_score', 0)
        if isinstance(score, (int, float)):
            total_score += score
        
        # Collect skill information
        if 'screening_metrics' in candidate:
            screening_metrics = candidate['screening_metrics']
            if isinstance(screening_metrics, dict):
                skills_data: Any = screening_metrics.get('skills', {})
                if isinstance(skills_data, dict):
                    found_skills_data: Any = skills_data.get('found_skills', [])
                    if isinstance(found_skills_data, list):
                        for skill_item in found_skills_data:
                            if isinstance(skill_item, str):
                                skill_matches.append(skill_item)
    
    avg_score = total_score / len(screened_results) if screened_results else 0
    
    # Count most common skills
    from collections import Counter
    skill_counts = Counter(skill_matches)
    
    # Get top candidate score safely
    top_score = 0
    for candidate in screened_results:
        score = candidate.get('overall_score', 0)
        if isinstance(score, (int, float)) and score > top_score:
            top_score = score
    
    return {
        "total_screened": len(screened_results),
        "average_score": round(avg_score, 2),
        "recommendations": recommendations,
        "top_candidate_score": top_score,
        "common_skills": dict(skill_counts.most_common(10)),
        "job_requirements": {
            "title": job_requirements.get('title', ''),
            "required_skills": job_requirements.get('skills_required', []),
            "experience_level": job_requirements.get('experience_level', '')
        }
    }

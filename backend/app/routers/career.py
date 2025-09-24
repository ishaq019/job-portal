from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional, cast

from app.database import get_db
from app.schemas.schemas import CareerAssessmentCreate, CareerAssessmentResponse, CareerRecommendation, SkillAnalysis
from app.models.models import CareerAssessment, User
from app.core.security import get_current_user
from app.ml.career_advisor import get_career_advisor

router = APIRouter()

@router.post("/assessment", response_model=CareerAssessmentResponse)
async def create_assessment(
    assessment: CareerAssessmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new career assessment."""
    db_assessment = CareerAssessment(
        assessment_type=assessment.assessment_type,
        questions_data=assessment.questions_data,
        responses_data=assessment.responses_data,
        user_id=current_user.id
    )
    
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)
    
    return db_assessment

@router.get("/assessments", response_model=List[CareerAssessmentResponse])
async def get_assessments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all assessments for the current user."""
    assessments = db.query(CareerAssessment).filter(
        CareerAssessment.user_id == current_user.id
    ).all()
    
    return assessments

@router.get("/recommendations", response_model=List[CareerRecommendation])
async def get_career_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[CareerRecommendation]:
    """Get career recommendations for the current user."""
    advisor = get_career_advisor()
    
    # Get user skills and experience
    user_skills = cast(List[str], current_user.skills) if isinstance(current_user.skills, list) else []  # type: ignore
    experience_years = int(current_user.experience_years) if isinstance(current_user.experience_years, int) else 0
    
    # Get recommendations
    recommendations_data = advisor.get_career_recommendations(user_skills, experience_years)  # type: ignore
    
    # Convert to schema format
    recommendations: List[CareerRecommendation] = []
    for rec in recommendations_data.get("recommendations", []):
        recommendations.append(CareerRecommendation(
            title=rec["title"],
            match_percentage=rec["match_percentage"],
            description=rec["description"],
            required_skills=rec["required_skills"],
            missing_skills=[],  # Simplified
            salary_range=rec["salary_range"],
            job_growth="Stable",  # Simplified
            learning_path=["Complete relevant courses", "Gain practical experience"]
        ))
    
    return recommendations

@router.get("/skill-analysis", response_model=SkillAnalysis)
async def analyze_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analyze user skills and provide recommendations."""
    advisor = get_career_advisor()
    
    user_skills = cast(List[str], current_user.skills) if isinstance(current_user.skills, list) else []  # type: ignore
    experience_years = int(current_user.experience_years) if isinstance(current_user.experience_years, int) else 0
    
    analysis = advisor.get_career_recommendations(user_skills, experience_years)
    skill_analysis = analysis.get("skill_analysis", {})
    
    return SkillAnalysis(
        present_skills=skill_analysis.get("present_skills", []),
        missing_skills=skill_analysis.get("suggested_skills", []),
        skill_gaps=["Communication", "Leadership"],  # Simplified
        improvement_suggestions=[
            "Take online courses in missing skills",
            "Practice with real projects",
            "Seek mentorship opportunities"
        ]
    )

@router.post("/assessment/{assessment_id}/complete")
async def complete_assessment(
    assessment_id: int,
    responses: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Complete a career assessment."""
    assessment = db.query(CareerAssessment).filter(
        CareerAssessment.id == assessment_id,
        CareerAssessment.user_id == current_user.id
    ).first()
    
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found"
        )
    
    # Update assessment with responses (JSON) and mark as completed using ORM to preserve JSON type
    try:
        assessment.responses_data = responses  # type: ignore[assignment]
        assessment.completed = True  # type: ignore[assignment]
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
    except Exception:
        db.rollback()
        raise
    
    return {"message": "Assessment completed successfully"}

from typing import Any

@router.get("/learning-paths")
async def get_learning_paths(
    skill: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get learning paths for specific skills."""
    # Simplified learning paths
    learning_paths = {
        "python": [
            "Learn Python basics",
            "Practice with projects",
            "Learn frameworks like Django/Flask",
            "Build portfolio projects"
        ],
        "javascript": [
            "Learn JavaScript fundamentals",
            "Study DOM manipulation",
            "Learn React or Vue.js",
            "Build full-stack applications"
        ],
        "data-science": [
            "Learn statistics and mathematics",
            "Master Python/R for data analysis",
            "Study machine learning algorithms",
            "Work on real datasets"
        ]
    }
    
    if skill and skill.lower() in learning_paths:
        return {"skill": skill, "path": learning_paths[skill.lower()]}
    
    return {"available_paths": list(learning_paths.keys())}

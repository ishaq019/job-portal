from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.schemas.schemas import UserResponse, UserUpdate, DashboardStats
from app.core.security import get_current_active_user, get_current_user
from app.database import get_db
from app.models.models import User, JobApplication, Resume, ActivityLog

def _build_recent_activity(db: Session, user_id: int, limit: int = 10):
    logs = (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == user_id)
        .order_by(desc(ActivityLog.created_at))
        .limit(limit)
        .all()
    )
    items: list[dict[str, object]] = []
    for log in logs:
        action = getattr(log, 'action', 'activity')
        created_at = getattr(log, 'created_at', None)
        items.append({
            "action": action,
            "time": created_at.isoformat() if created_at else None,
            "resource_type": getattr(log, 'resource_type', None),
            "resource_id": getattr(log, 'resource_id', None)
        })
    return items

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """Get the profile of the currently authenticated user."""
    return current_user

@router.put("/me", response_model=UserResponse)
def update_current_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update the profile of the currently authenticated user."""
    for key, value in user_update.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return current_user

@router.get("/me/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Aggregate dashboard statistics for the current user."""
    user_id = int(getattr(current_user, 'id'))  # ensure plain int
    # Applications
    apps = db.query(JobApplication).filter(JobApplication.user_id == user_id).all()
    total_apps = len(apps)
    # Extract plain status strings
    app_statuses = [str(getattr(a, 'status', '')) for a in apps]
    pending = len([s for s in app_statuses if s == 'pending'])
    interviews = len([s for s in app_statuses if s == 'interview'])
    # Resume best ATS score
    resumes = db.query(Resume).filter(Resume.user_id == user_id).all()
    best_score: float | None = None
    if resumes:
        numeric_scores: list[float] = []
        for r in resumes:
            val = getattr(r, 'ats_score', None)
            if isinstance(val, (int, float)):
                numeric_scores.append(float(val))
        if numeric_scores:
            best_score = max(numeric_scores)
    # Profile views derived from activity log for now (action = 'profile_view')
    profile_views = db.query(ActivityLog).filter(ActivityLog.resource_type == 'user', ActivityLog.resource_id == user_id, ActivityLog.action == 'profile_view').count()
    # Recent activity
    recent_activity = _build_recent_activity(db, user_id, limit=10)
    return DashboardStats(
        total_applications=total_apps,
        pending_applications=pending,
        interviews_scheduled=interviews,
        profile_views=profile_views,
        resume_score=best_score,
        recent_activity=recent_activity
    )

@router.post("/{user_id}/view")
def log_profile_view(
    user_id: int,
    viewer: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Log that a user profile was viewed (increment profile views metric via activity log)."""
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        from fastapi import HTTPException, status as st
        raise HTTPException(status_code=st.HTTP_404_NOT_FOUND, detail="User not found")
    try:
        db.add(ActivityLog(user_id=viewer.id, action="profile_view", resource_type="user", resource_id=user_id))
        db.commit()
    except Exception:
        db.rollback()
    return {"message": "Profile view logged"}

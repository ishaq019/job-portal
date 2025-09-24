from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.schemas import UserCreate, UserLogin, Token, PasswordResetRequest, PasswordResetConfirm
from app.core.security import get_password_hash, authenticate_user, create_access_token
from app.database import get_db
from app.models.models import User
from app.core.email import send_email
from datetime import timedelta, datetime, timezone
import secrets
from app.core.config import settings
from app.models.models import ActivityLog

router = APIRouter()

# In-memory password reset tokens with expiry {token: (email, expires_at)}
password_reset_tokens: dict[str, tuple[str, datetime]] = {}

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)) -> Token:
    """Register a new user and return auth token."""
    existing_user = db.query(User).filter((User.email == user.email) | (User.username == user.username)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered."
        )
    hashed_password = get_password_hash(user.password)
    new_user = User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        hashed_password=hashed_password,
        user_type=user.user_type,
        phone=user.phone,
        location=user.location,
        bio=user.bio
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    try:
        db.add(ActivityLog(user_id=new_user.id, action="register", resource_type="user", resource_id=new_user.id))
        db.commit()
    except Exception:
        db.rollback()
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": new_user.username}, expires_delta=access_token_expires)
    # Send welcome email (best effort)
    try:
        send_email(str(new_user.email), "Welcome to TalentForge", f"Hello {new_user.full_name}, your account has been created successfully.")
    except Exception:
        pass
    return Token(access_token=access_token, token_type="bearer", user=new_user)

@router.post("/forgot-password")
def forgot_password(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    """Initiate password reset - generates a token (mock)."""
    user = db.query(User).filter(User.email == payload.email).first()
    if user:
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)
        password_reset_tokens[token] = (str(user.email), expires_at)
        try:
            send_email(str(user.email), "Password Reset", f"Use this token to reset your password: {token}")
        except Exception:
            pass
        try:
            db.add(ActivityLog(user_id=user.id, action="forgot_password", resource_type="user", resource_id=user.id))
            db.commit()
        except Exception:
            db.rollback()
        return {"message": "Password reset instructions sent"}
    return {"message": "If the email exists, password reset instructions have been sent"}

@router.post("/reset-password")
def reset_password(payload: PasswordResetConfirm, db: Session = Depends(get_db)):
    """Reset password using provided token (mock)."""
    token_record = password_reset_tokens.get(payload.token)
    if not token_record:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    email, expires_at = token_record
    if datetime.now(timezone.utc) > expires_at:
        password_reset_tokens.pop(payload.token, None)
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    setattr(user, 'hashed_password', get_password_hash(payload.new_password))
    db.commit()
    # Invalidate token
    password_reset_tokens.pop(payload.token, None)
    try:
        db.add(ActivityLog(user_id=user.id, action="reset_password", resource_type="user", resource_id=user.id))
        db.commit()
    except Exception:
        db.rollback()
    try:
        send_email(str(user.email), "Password Reset Successful", "Your password has been reset successfully.")
    except Exception:
        pass
    return {"message": "Password reset successful"}

@router.post("/login", response_model=Token)
def login_user(user: UserLogin, db: Session = Depends(get_db)) -> Token:
    """Authenticate user and return access token."""
    authenticated_user = authenticate_user(db, user.email, user.password, user.user_type)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials."
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    username = getattr(authenticated_user, "username", None)
    if not username or isinstance(username, type(User.username)):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve username."
        )
    access_token = create_access_token(
        data={"sub": username},
        expires_delta=access_token_expires
    )
    # Send login notification (best effort)
    try:
        user_email = getattr(authenticated_user, "email", None)
        full_name_val = getattr(authenticated_user, "full_name", None)
        username_val = getattr(authenticated_user, "username", "")
        if user_email:
            send_email(str(user_email), "Login Notification", f"Hello {full_name_val or username_val}, you have successfully logged in.")
    except Exception:
        pass
    try:
        auth_id = getattr(authenticated_user, "id", None)
        if auth_id is not None:
            db.add(ActivityLog(user_id=auth_id, action="login", resource_type="user", resource_id=auth_id))
        db.commit()
    except Exception:
        db.rollback()
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=authenticated_user
    )

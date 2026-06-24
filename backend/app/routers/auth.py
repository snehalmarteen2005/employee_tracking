"""Authentication router — Member 2 implements this."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.database import get_db
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse
from fastapi.security import OAuth2PasswordRequestForm
from app.services.auth_service import auth_service
from app.utils.security import decode_access_token
from app.dependencies import get_current_user

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Register a new user."""
    user = auth_service.register(db, payload.email, payload.password, payload.full_name, payload.role)
    return user


@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Authenticate user and return JWT token (OAuth2 form)."""
    result = auth_service.authenticate(db, form_data.username, form_data.password)
    return {"access_token": result["access_token"], "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user = Depends(get_current_user)):
    """Get current authenticated user info."""
    return current_user

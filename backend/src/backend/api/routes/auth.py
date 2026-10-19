from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from jose import jwt
from datetime import datetime, timedelta
from backend.config import get_settings

router = APIRouter(prefix="/api", tags=["auth"])
settings = get_settings()


class LoginRequest(BaseModel):
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


@router.post("/admin/login", response_model=LoginResponse)
def admin_login(payload: LoginRequest):
    if payload.password != settings.admin_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )
    
    expires = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    token = jwt.encode(
        {"exp": expires, "admin": True},
        settings.secret_key,
        algorithm=settings.algorithm
    )
    
    return {"access_token": token, "token_type": "bearer"}

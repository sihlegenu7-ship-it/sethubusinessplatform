import hmac
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, status
from jose import jwt
from pydantic import BaseModel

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
    if not hmac.compare_digest(payload.password.encode(), settings.admin_password.encode()):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )

    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    token = jwt.encode(
        {"exp": expires, "admin": True},
        settings.secret_key,
        algorithm=settings.algorithm
    )

    return {"access_token": token, "token_type": "bearer"}

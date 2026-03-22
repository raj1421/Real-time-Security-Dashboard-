"""Auth API: register, login."""
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, EmailStr

from src.api.dependencies import get_client_info, get_current_user, get_db
from src.auth.jwt import create_access_token
from src.websocket.realtime import broadcast_login_attempt
from src.auth.password import hash_password, verify_password
from src.db.models import User
from src.db.repositories import LoginAttemptRepository, UserRepository
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginMfaRequest(BaseModel):
    temp_token: str  # JWT with mfa_pending
    totp_code: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginResponse(BaseModel):
    mfa_required: bool
    temp_token: str | None = None
    access_token: str | None = None
    token_type: str = "bearer"


# Rate limiting: simple in-memory (use Redis in production)
_login_attempts: dict[str, list[float]] = {}
RATE_LIMIT_COUNT = 5
RATE_LIMIT_WINDOW = 60  # seconds


def _check_rate_limit(ip: str) -> bool:
    import time
    now = time.time()
    if ip not in _login_attempts:
        _login_attempts[ip] = []
    attempts = _login_attempts[ip]
    attempts = [t for t in attempts if now - t < RATE_LIMIT_WINDOW]
    if len(attempts) >= RATE_LIMIT_COUNT:
        return False
    attempts.append(now)
    _login_attempts[ip] = attempts
    return True


class MeResponse(BaseModel):
    id: int
    email: str
    mfa_enabled: bool


@router.get("/me", response_model=MeResponse)
async def me(user: Annotated[User, Depends(get_current_user)]):
    return MeResponse(id=user.id, email=user.email, mfa_enabled=user.mfa_enabled)


@router.post("/register", response_model=AuthResponse)
async def register(
    body: RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    repo = UserRepository(db)
    existing = await repo.get_by_email(body.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    if len(body.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters",
        )
    user = await repo.create(body.email, hash_password(body.password))
    token = create_access_token({"sub": str(user.id)})
    return AuthResponse(access_token=token)


@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    ip, user_agent = await get_client_info(request)
    if ip and not _check_rate_limit(ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Try again later.",
        )

    repo = UserRepository(db)
    attempt_repo = LoginAttemptRepository(db)

    user = await repo.get_by_email(body.email)
    if not user:
        attempt = await attempt_repo.create(
            email_attempted=body.email,
            success=False,
            ip_address=ip,
            user_agent=user_agent,
            failure_reason="User not found",
        )
        await broadcast_login_attempt(_attempt_to_dict(attempt))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(body.password, user.password_hash):
        attempt = await attempt_repo.create(
            email_attempted=body.email,
            success=False,
            user_id=user.id,
            ip_address=ip,
            user_agent=user_agent,
            failure_reason="Invalid password",
        )
        await broadcast_login_attempt(_attempt_to_dict(attempt, user.id))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if user.mfa_enabled:
        temp_token = create_access_token(
            {"sub": str(user.id), "mfa_pending": True},
            expires_delta=timedelta(minutes=5),
        )
        attempt = await attempt_repo.create(
            email_attempted=body.email,
            success=True,
            user_id=user.id,
            ip_address=ip,
            user_agent=user_agent,
        )
        await broadcast_login_attempt(_attempt_to_dict(attempt, user.id))
        return LoginResponse(mfa_required=True, temp_token=temp_token)

    attempt = await attempt_repo.create(
        email_attempted=body.email,
        success=True,
        user_id=user.id,
        ip_address=ip,
        user_agent=user_agent,
    )
    await broadcast_login_attempt(_attempt_to_dict(attempt, user.id))
    token = create_access_token({"sub": str(user.id)})
    return LoginResponse(mfa_required=False, access_token=token)


@router.post("/login/mfa", response_model=AuthResponse)
async def login_mfa(
    body: LoginMfaRequest,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    from src.auth.jwt import decode_access_token
    from src.auth.totp import verify_totp

    payload = decode_access_token(body.temp_token)
    if not payload or not payload.get("mfa_pending"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired temp token",
        )
    user_id = int(payload["sub"])

    repo = UserRepository(db)
    attempt_repo = LoginAttemptRepository(db)
    user = await repo.get_by_id(user_id)
    if not user or not user.mfa_secret_encrypted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="MFA not configured",
        )

    from src.auth.mfa_crypto import decrypt_mfa_secret
    secret = decrypt_mfa_secret(user.mfa_secret_encrypted)
    if not verify_totp(secret, body.totp_code):
        ip, user_agent = await get_client_info(request)
        attempt = await attempt_repo.create(
            email_attempted=user.email,
            success=False,
            user_id=user.id,
            ip_address=ip,
            user_agent=user_agent,
            failure_reason="Invalid TOTP",
        )
        await broadcast_login_attempt(_attempt_to_dict(attempt, user.id))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid verification code",
        )

    ip, user_agent = await get_client_info(request)
    attempt = await attempt_repo.create(
        email_attempted=user.email,
        success=True,
        user_id=user.id,
        ip_address=ip,
        user_agent=user_agent,
    )
    await broadcast_login_attempt(_attempt_to_dict(attempt, user.id))

    token = create_access_token({"sub": str(user.id)})
    return AuthResponse(access_token=token)


def _attempt_to_dict(attempt, user_id=None) -> dict:
    return {
        "id": attempt.id,
        "user_id": user_id if user_id is not None else attempt.user_id,
        "email_attempted": attempt.email_attempted,
        "success": attempt.success,
        "ip_address": attempt.ip_address,
        "user_agent": attempt.user_agent,
        "failure_reason": attempt.failure_reason,
        "created_at": attempt.created_at.isoformat() if attempt.created_at else None,
    }

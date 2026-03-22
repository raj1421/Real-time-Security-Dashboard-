"""Dashboard API: login attempts, stats."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user_id, get_db
from src.db.models import LoginAttempt
from src.db.repositories import LoginAttemptRepository

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


class LoginAttemptOut(BaseModel):
    id: int
    email_attempted: str
    success: bool
    ip_address: str | None
    user_agent: str | None
    failure_reason: str | None
    created_at: str

    class Config:
        from_attributes = True


class StatsOut(BaseModel):
    total: int
    success: int
    failed: int
    since_hours: int


@router.get("/attempts", response_model=list[LoginAttemptOut])
async def get_attempts(
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    repo = LoginAttemptRepository(db)
    attempts = await repo.get_paginated(user_id=user_id, limit=limit, offset=offset)
    return [
        LoginAttemptOut(
            id=a.id,
            email_attempted=a.email_attempted,
            success=a.success,
            ip_address=a.ip_address,
            user_agent=a.user_agent,
            failure_reason=a.failure_reason,
            created_at=a.created_at.isoformat() if a.created_at else "",
        )
        for a in attempts
    ]


@router.get("/stats", response_model=StatsOut)
async def get_stats(
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Annotated[AsyncSession, Depends(get_db)],
    since_hours: int = Query(24, ge=1, le=168),
):
    repo = LoginAttemptRepository(db)
    stats = await repo.get_stats(user_id=user_id, since_hours=since_hours)
    return StatsOut(**stats)

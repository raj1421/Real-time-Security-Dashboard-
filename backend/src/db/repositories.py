"""Database repositories."""
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import LoginAttempt, User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, email: str, password_hash: str) -> User:
        user = User(email=email, password_hash=password_hash)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update_mfa(
        self,
        user_id: int,
        mfa_secret_encrypted: str | None,
        mfa_enabled: bool = True,
    ) -> User | None:
        user = await self.get_by_id(user_id)
        if not user:
            return None
        user.mfa_secret_encrypted = mfa_secret_encrypted
        user.mfa_enabled = mfa_enabled
        await self.db.flush()
        await self.db.refresh(user)
        return user


class LoginAttemptRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        email_attempted: str,
        success: bool,
        user_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        failure_reason: Optional[str] = None,
    ) -> LoginAttempt:
        attempt = LoginAttempt(
            user_id=user_id,
            email_attempted=email_attempted,
            success=success,
            ip_address=ip_address,
            user_agent=user_agent,
            failure_reason=failure_reason,
        )
        self.db.add(attempt)
        await self.db.flush()
        await self.db.refresh(attempt)
        return attempt

    async def get_paginated(
        self,
        user_id: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[LoginAttempt]:
        q = select(LoginAttempt).order_by(LoginAttempt.created_at.desc())
        if user_id is not None:
            q = q.where(LoginAttempt.user_id == user_id)
        q = q.limit(limit).offset(offset)
        result = await self.db.execute(q)
        return list(result.scalars().all())

    async def get_stats(
        self,
        user_id: Optional[int] = None,
        since_hours: int = 24,
    ) -> dict:
        since = datetime.now(timezone.utc) - timedelta(hours=since_hours)
        conditions = [LoginAttempt.created_at >= since]
        if user_id is not None:
            conditions.append(LoginAttempt.user_id == user_id)

        total_r = await self.db.execute(
            select(func.count(LoginAttempt.id)).where(*conditions)
        )
        success_r = await self.db.execute(
            select(func.count(LoginAttempt.id)).where(
                *conditions, LoginAttempt.success == True  # noqa: E712
            )
        )
        fail_r = await self.db.execute(
            select(func.count(LoginAttempt.id)).where(
                *conditions, LoginAttempt.success == False  # noqa: E712
            )
        )

        total = total_r.scalar() or 0
        success = success_r.scalar() or 0
        fail = fail_r.scalar() or 0

        return {
            "total": total,
            "success": success,
            "failed": fail,
            "since_hours": since_hours,
        }

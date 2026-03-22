"""MFA API: setup, verify, disable."""
from typing import Annotated

import qrcode
import qrcode.image.svg
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user, get_db
from src.auth.mfa_crypto import decrypt_mfa_secret, encrypt_mfa_secret
from src.auth.totp import generate_secret, get_provisioning_uri, verify_totp
from src.config import get_settings
from src.db.models import User
from src.db.repositories import UserRepository

router = APIRouter(prefix="/api/mfa", tags=["mfa"])


class MfaSetupResponse(BaseModel):
    secret: str
    provisioning_uri: str
    qr_svg: str


class MfaVerifyRequest(BaseModel):
    totp_code: str
    secret: str  # From setup - not stored until verified


class MfaDisableRequest(BaseModel):
    totp_code: str


@router.get("/setup", response_model=MfaSetupResponse)
async def mfa_setup(
    user: Annotated[User, Depends(get_current_user)],
):
    if user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA already enabled",
        )
    settings = get_settings()
    secret = generate_secret()
    uri = get_provisioning_uri(
        secret,
        account_name=user.email,
        issuer=settings.totp_issuer,
    )
    # Generate QR as SVG
    factory = qrcode.image.svg.SvgPathImage
    img = qrcode.make(uri, image_factory=factory)
    import io
    buf = io.BytesIO()
    img.save(buf)
    qr_svg = buf.getvalue().decode()
    return MfaSetupResponse(
        secret=secret,
        provisioning_uri=uri,
        qr_svg=qr_svg,
    )


@router.post("/verify")
async def mfa_verify(
    body: MfaVerifyRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    if user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA already enabled",
        )
    if not verify_totp(body.secret, body.totp_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code",
        )
    repo = UserRepository(db)
    encrypted = encrypt_mfa_secret(body.secret)
    await repo.update_mfa(user.id, encrypted, mfa_enabled=True)
    return {"message": "MFA enabled successfully"}


@router.post("/disable")
async def mfa_disable(
    body: MfaDisableRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    if not user.mfa_enabled or not user.mfa_secret_encrypted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not enabled",
        )
    secret = decrypt_mfa_secret(user.mfa_secret_encrypted)
    if not verify_totp(secret, body.totp_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code",
        )
    repo = UserRepository(db)
    await repo.update_mfa(user.id, None, mfa_enabled=False)
    return {"message": "MFA disabled successfully"}

"""Encrypt/decrypt MFA secret at rest using Fernet."""
import base64
import os
from typing import Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from src.config import get_settings


def _get_fernet() -> Fernet:
    settings = get_settings()
    key = settings.mfa_encryption_key
    if key:
        try:
            return Fernet(key.encode() if isinstance(key, str) else key)
        except Exception:
            pass
    # Fallback: derive from jwt_secret (less secure, for dev)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"mfa_secret_salt",
        iterations=100000,
    )
    derived = base64.urlsafe_b64encode(
        kdf.derive(settings.jwt_secret.encode())
    )
    return Fernet(derived)


def encrypt_mfa_secret(secret: str) -> str:
    f = _get_fernet()
    return f.encrypt(secret.encode()).decode()


def decrypt_mfa_secret(encrypted: str) -> str:
    f = _get_fernet()
    return f.decrypt(encrypted.encode()).decode()

"""Argon2 password hashing, JWT tokens, and RBAC dependencies."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from f1ms_api.config import get_settings
from f1ms_api.db.orm_models import User
from f1ms_api.db.session import get_db

_password_hasher = PasswordHash.recommended()
_bearer = HTTPBearer(auto_error=False)
_INSECURE_SECRETS = {
    "f1ms-modern-dev-secret-key-change-in-production-64chars",
    "change-this-to-a-long-random-secret-key-in-production",
}


def get_validated_secret_key() -> str:
    settings = get_settings()
    env = settings.app_env.strip().lower()
    secret = settings.app_secret_key
    low = secret.strip().lower()
    is_insecure = (
        secret in _INSECURE_SECRETS
        or "change-in-production" in low
        or "change-this-" in low
        or len(secret.strip()) < 32
    )
    if env not in ("development", "dev", "test", "testing") and is_insecure:
        raise RuntimeError(
            "Configuración insegura: define una APP_SECRET_KEY aleatoria de al menos 32 caracteres."
        )
    return secret


def hash_password(plain_password: str) -> str:
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return _password_hasher.verify(plain_password, password_hash)


def create_token(subject: str, role: str, token_type: str = "access") -> str:
    settings = get_settings()
    secret = get_validated_secret_key()
    now = datetime.now(UTC)
    delta = (
        timedelta(minutes=settings.access_token_expire_minutes)
        if token_type == "access"
        else timedelta(days=settings.refresh_token_expire_days)
    )
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + delta).timestamp()),
    }
    return jwt.encode(payload, secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    settings = get_settings()
    secret = get_validated_secret_key()
    try:
        payload = jwt.decode(token, secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticación inválido o expirado.",
        ) from exc
    if payload.get("type") != expected_type or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tipo de token inválido.",
        )
    return payload


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere autenticación Bearer.",
        )
    payload = decode_token(credentials.credentials, expected_type="access")
    user = (await db.execute(select(User).where(User.id == payload["sub"]))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado.")
    return user


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    if credentials is None:
        return None
    try:
        payload = decode_token(credentials.credentials, expected_type="access")
    except HTTPException:
        return None
    return (await db.execute(select(User).where(User.id == payload["sub"]))).scalar_one_or_none()


async def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol ADMIN para esta operación.",
        )
    return user


async def require_manager_or_admin(user: User = Depends(get_current_user)) -> User:
    if user.role not in ("ADMIN", "MANAGER"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol MANAGER o ADMIN.",
        )
    return user

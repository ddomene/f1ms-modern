"""Argon2 password hashing, JWT tokens, and RBAC dependencies."""

from __future__ import annotations

import logging
import time
import uuid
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

logger = logging.getLogger("f1ms_api.auth")

_password_hasher = PasswordHash.recommended()
_bearer = HTTPBearer(auto_error=False)
_REVOKED_JTIS: dict[str, float] = {}
_auth_redis: Any = None
_auth_redis_override: Any = None
_auth_redis_backoff_until: float = 0.0
_REDIS_BACKOFF_SECONDS = 30.0
_REVOKED_PREFIX = "f1ms:auth:revoked_jti:"


def set_auth_redis_for_tests(client: Any) -> None:
    """Inject a mock/fake async Redis client in tests (pass None to clear)."""
    global _auth_redis_override, _auth_redis_backoff_until
    _auth_redis_override = client
    _auth_redis_backoff_until = 0.0


def get_auth_redis() -> Any:
    """Return an async Redis client for shared multi-worker Auth state, or None on fallback."""
    global _auth_redis
    if _auth_redis_override is not None:
        return _auth_redis_override
    settings = get_settings()
    if settings.app_env.strip().lower() in ("test", "testing") or not settings.redis_url:
        return None
    if time.monotonic() < _auth_redis_backoff_until:
        return None
    if _auth_redis is None:
        try:
            import redis.asyncio as aioredis

            _auth_redis = aioredis.from_url(
                settings.redis_url,
                socket_connect_timeout=0.35,
                socket_timeout=0.35,
                decode_responses=True,
            )
        except Exception:
            mark_auth_redis_unavailable()
            return None
    return _auth_redis


def mark_auth_redis_unavailable() -> None:
    """Temporarily disable Redis auth calls after a transport error so requests stay fast."""
    global _auth_redis_backoff_until
    _auth_redis_backoff_until = time.monotonic() + _REDIS_BACKOFF_SECONDS


async def close_auth_redis() -> None:
    """Close cached async Redis auth connection pool on app shutdown."""
    global _auth_redis, _auth_redis_backoff_until
    client = _auth_redis
    _auth_redis = None
    _auth_redis_backoff_until = 0.0
    if client is not None:
        try:
            await client.aclose()
        except Exception:
            pass


def _prune_revoked_jtis(now_ts: float | None = None) -> None:
    now = now_ts if now_ts is not None else time.time()
    expired = [jti for jti, exp in _REVOKED_JTIS.items() if exp <= now]
    for jti in expired:
        _REVOKED_JTIS.pop(jti, None)


def revoke_jti(jti: str | None, exp: float | int | None = None) -> None:
    if not jti:
        return
    now = time.time()
    _prune_revoked_jtis(now)
    _REVOKED_JTIS[jti] = float(exp) if exp is not None else now + 7 * 86400


async def revoke_jti_async(jti: str | None, exp: float | int | None = None) -> None:
    """Revoke JWT ID locally and in Redis (when reachable) for multi-worker consistency."""
    if not jti:
        return
    revoke_jti(jti, exp)
    client = get_auth_redis()
    if client is None:
        return
    ttl = max(60, int((float(exp) - time.time()) if exp is not None else 7 * 86400))
    try:
        await client.setex(f"{_REVOKED_PREFIX}{jti}", ttl, "1")
    except Exception:
        logger.debug("Redis unavailable during JTI revoke; falling back to local memory store.")
        mark_auth_redis_unavailable()


def is_jti_revoked(jti: str | None) -> bool:
    if not jti:
        return False
    _prune_revoked_jtis()
    return jti in _REVOKED_JTIS


async def is_jti_revoked_async(jti: str | None) -> bool:
    """Check both local memory and Redis revocation store (with graceful fallback)."""
    if not jti:
        return False
    if is_jti_revoked(jti):
        return True
    client = get_auth_redis()
    if client is None:
        return False
    try:
        exists = await client.exists(f"{_REVOKED_PREFIX}{jti}")
        if bool(exists):
            revoke_jti(jti)
            return True
    except Exception:
        logger.debug("Redis unavailable during JTI lookup; falling back to local memory store.")
        mark_auth_redis_unavailable()
    return False


def reset_revoked_jtis() -> None:
    _REVOKED_JTIS.clear()
_INSECURE_SECRETS = {
    "f1ms-modern-dev-secret-key-change-in-production-64chars",
    "change-this-to-a-long-random-secret-key-in-production",
    "replace-me-with-32plus-char-random-secret-key-before-prod",
}
_INSECURE_SUBSTRINGS = (
    "change-in-production",
    "change-this-",
    "replace-me",
    "replace-this",
    "changeme",
    "before-prod",
    "default-secret",
)


def get_validated_secret_key() -> str:
    settings = get_settings()
    env = settings.app_env.strip().lower()
    secret = settings.app_secret_key
    stripped = secret.strip()
    low = stripped.lower()
    is_insecure = (
        stripped in _INSECURE_SECRETS
        or any(tok in low for tok in _INSECURE_SUBSTRINGS)
        or len(stripped) < 32
        or len(set(stripped)) < 10
    )
    if env not in ("development", "dev", "test", "testing") and is_insecure:
        raise RuntimeError(
            "Configuración insegura: define una APP_SECRET_KEY aleatoria de al menos 32 caracteres y alta entropía."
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
        "jti": str(uuid.uuid4()),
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
    if is_jti_revoked(payload.get("jti")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticación revocado o ya utilizado.",
        )
    return payload


async def decode_token_async(token: str, expected_type: str = "access") -> dict[str, Any]:
    payload = decode_token(token, expected_type=expected_type)
    if await is_jti_revoked_async(payload.get("jti")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticación revocado o ya utilizado.",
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
    payload = await decode_token_async(credentials.credentials, expected_type="access")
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
        payload = await decode_token_async(credentials.credentials, expected_type="access")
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

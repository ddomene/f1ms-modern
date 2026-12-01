"""Authentication, RBAC user management, and permanent 404-locking /setup-admin router."""

from __future__ import annotations

import asyncio
import re
import time

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from f1ms_api.auth.security import (
    create_token,
    decode_token_async,
    get_auth_redis,
    get_current_user,
    hash_password,
    mark_auth_redis_unavailable,
    require_admin,
    reset_revoked_jtis,
    revoke_jti_async,
    verify_password,
)
from f1ms_api.db.orm_models import TeamRecord, User
from f1ms_api.db.session import get_db

router = APIRouter(prefix="/api/auth", tags=["Auth & Setup"])
_setup_admin_lock = asyncio.Lock()

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_LOGIN_WINDOW_S = 60.0
_MAX_FAILED_PER_KEY = 10
_MAX_FAILED_PER_IP = 30
_FAILED_LOGIN_ATTEMPTS: dict[str, list[float]] = {}
_FAILED_IP_ATTEMPTS: dict[str, list[float]] = {}


def reset_auth_runtime_state() -> None:
    """Clear in-memory rate-limit counters and revoked JTI set (used by test fixtures)."""
    _FAILED_LOGIN_ATTEMPTS.clear()
    _FAILED_IP_ATTEMPTS.clear()
    reset_revoked_jtis()


def _prune_window(bucket: list[float], now: float) -> list[float]:
    cutoff = now - _LOGIN_WINDOW_S
    return [ts for ts in bucket if ts >= cutoff]


def _check_login_rate_limit(client_ip: str, ident_key: str) -> None:
    now = time.monotonic()
    ip_hits = _prune_window(_FAILED_IP_ATTEMPTS.get(client_ip, []), now)
    _FAILED_IP_ATTEMPTS[client_ip] = ip_hits
    key_hits = _prune_window(_FAILED_LOGIN_ATTEMPTS.get(ident_key, []), now)
    _FAILED_LOGIN_ATTEMPTS[ident_key] = key_hits
    if len(key_hits) >= _MAX_FAILED_PER_KEY or len(ip_hits) >= _MAX_FAILED_PER_IP:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Demasiados intentos de inicio de sesión fallidos. Espera 60 segundos antes de reintentar.",
            headers={"Retry-After": str(int(_LOGIN_WINDOW_S))},
        )


def _record_login_failure(client_ip: str, ident_key: str) -> None:
    now = time.monotonic()
    _FAILED_IP_ATTEMPTS[client_ip] = _prune_window(_FAILED_IP_ATTEMPTS.get(client_ip, []), now) + [now]
    _FAILED_LOGIN_ATTEMPTS[ident_key] = _prune_window(_FAILED_LOGIN_ATTEMPTS.get(ident_key, []), now) + [now]


def _clear_login_failures(ident_key: str) -> None:
    _FAILED_LOGIN_ATTEMPTS.pop(ident_key, None)


_RL_IP_PREFIX = "f1ms:auth:rl:ip:"
_RL_KEY_PREFIX = "f1ms:auth:rl:key:"


async def _check_login_rate_limit_async(client_ip: str, ident_key: str) -> None:
    client = get_auth_redis()
    if client is not None:
        try:
            ip_raw, key_raw = await client.mget(f"{_RL_IP_PREFIX}{client_ip}", f"{_RL_KEY_PREFIX}{ident_key}")
            ip_count = int(ip_raw or 0)
            key_count = int(key_raw or 0)
            if key_count >= _MAX_FAILED_PER_KEY or ip_count >= _MAX_FAILED_PER_IP:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Demasiados intentos de inicio de sesión fallidos. Espera 60 segundos antes de reintentar.",
                    headers={"Retry-After": str(int(_LOGIN_WINDOW_S))},
                )
            return
        except HTTPException:
            raise
        except Exception:
            mark_auth_redis_unavailable()
    _check_login_rate_limit(client_ip, ident_key)


async def _record_login_failure_async(client_ip: str, ident_key: str) -> None:
    _record_login_failure(client_ip, ident_key)
    client = get_auth_redis()
    if client is None:
        return
    ttl = int(_LOGIN_WINDOW_S)
    try:
        ip_key = f"{_RL_IP_PREFIX}{client_ip}"
        id_key = f"{_RL_KEY_PREFIX}{ident_key}"
        ip_cnt = await client.incr(ip_key)
        if int(ip_cnt) == 1:
            await client.expire(ip_key, ttl)
        id_cnt = await client.incr(id_key)
        if int(id_cnt) == 1:
            await client.expire(id_key, ttl)
    except Exception:
        mark_auth_redis_unavailable()


async def _clear_login_failures_async(ident_key: str) -> None:
    _clear_login_failures(ident_key)
    client = get_auth_redis()
    if client is None:
        return
    try:
        await client.delete(f"{_RL_KEY_PREFIX}{ident_key}")
    except Exception:
        mark_auth_redis_unavailable()


def _validate_username_value(v: str) -> str:
    cleaned = v.strip()
    if len(cleaned) < 3 or len(cleaned) > 64 or not _USERNAME_RE.match(cleaned):
        raise ValueError("El nombre de usuario debe tener 3–64 caracteres válidos (letras, números, '_', '.' o '-').")
    return cleaned


def _validate_email_value(v: str) -> str:
    cleaned = v.strip().lower()
    if len(cleaned) < 5 or len(cleaned) > 128 or not _EMAIL_RE.match(cleaned):
        raise ValueError("Introduce una dirección de correo electrónico válida.")
    return cleaned


def _validate_password_value(v: str) -> str:
    if len(v.strip()) < 8 or len(v) > 128:
        raise ValueError("La contraseña debe tener al menos 8 caracteres no vacíos (máximo 128).")
    return v


class SetupAdminRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=128)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def _v_username(cls, v: str) -> str:
        return _validate_username_value(v)

    @field_validator("email")
    @classmethod
    def _v_email(cls, v: str) -> str:
        return _validate_email_value(v)

    @field_validator("password")
    @classmethod
    def _v_password(cls, v: str) -> str:
        return _validate_password_value(v)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=4096)


class LogoutRequest(BaseModel):
    refresh_token: str | None = None


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=128)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="MANAGER", pattern="^(ADMIN|MANAGER|VIEWER)$")
    team_id: str | None = None

    @field_validator("username")
    @classmethod
    def _v_username(cls, v: str) -> str:
        return _validate_username_value(v)

    @field_validator("email")
    @classmethod
    def _v_email(cls, v: str) -> str:
        return _validate_email_value(v)

    @field_validator("password")
    @classmethod
    def _v_password(cls, v: str) -> str:
        return _validate_password_value(v)


async def _admin_exists(db: AsyncSession) -> bool:
    count = (await db.execute(select(func.count(User.id)).where(User.role == "ADMIN"))).scalar_one()
    return int(count or 0) > 0


@router.get("/setup-status")
async def setup_status(db: AsyncSession = Depends(get_db)) -> dict[str, bool]:
    return {"needs_setup": not await _admin_exists(db)}


@router.get("/setup-admin")
async def get_setup_admin(db: AsyncSession = Depends(get_db)) -> dict[str, object]:
    if await _admin_exists(db):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    return {"setup_open": True, "message": "Crea la cuenta principal de administrador."}


@router.post("/setup-admin", status_code=status.HTTP_201_CREATED)
async def create_first_admin(
    payload: SetupAdminRequest, db: AsyncSession = Depends(get_db)
) -> dict[str, object]:
    async with _setup_admin_lock:
        if await _admin_exists(db):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")

        user = User(
            username=payload.username.strip(),
            email=payload.email.strip().lower(),
            password_hash=hash_password(payload.password),
            role="ADMIN",
        )
        db.add(user)
        try:
            await db.flush()
            admin_count = (
                await db.execute(select(func.count(User.id)).where(User.role == "ADMIN"))
            ).scalar_one()
            if int(admin_count or 0) > 1:
                await db.rollback()
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
            await db.commit()
        except IntegrityError as exc:
            await db.rollback()
            if await _admin_exists(db):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found") from exc
            raise HTTPException(status_code=409, detail="El usuario o email ya existe.") from exc
        await db.refresh(user)
    return {
        "access_token": create_token(user.id, user.role, "access"),
        "refresh_token": create_token(user.id, user.role, "refresh"),
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "team_id": user.team_id,
        },
    }


@router.post("/login")
async def login(
    payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> dict[str, object]:
    ident = payload.username.strip()
    client_ip = request.client.host if request.client else "unknown"
    ident_key = f"{client_ip}:{ident.lower()}"
    await _check_login_rate_limit_async(client_ip, ident_key)

    user = (
        await db.execute(
            select(User).where((User.username == ident) | (User.email == ident.lower()))
        )
    ).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        await _record_login_failure_async(client_ip, ident_key)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas.")
    await _clear_login_failures_async(ident_key)
    return {
        "access_token": create_token(user.id, user.role, "access"),
        "refresh_token": create_token(user.id, user.role, "refresh"),
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "team_id": user.team_id,
        },
    }


@router.post("/refresh")
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)) -> dict[str, object]:
    data = await decode_token_async(payload.refresh_token, expected_type="refresh")
    user = (await db.execute(select(User).where(User.id == data["sub"]))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado.")
    # Single-use refresh token rotation: revoke consumed JTI before issuing replacement pair
    await revoke_jti_async(data.get("jti"), data.get("exp"))
    return {
        "access_token": create_token(user.id, user.role, "access"),
        "refresh_token": create_token(user.id, user.role, "refresh"),
        "token_type": "bearer",
    }


@router.post("/logout")
async def logout(payload: LogoutRequest | None = None) -> dict[str, bool]:
    if payload and payload.refresh_token:
        try:
            data = await decode_token_async(payload.refresh_token, expected_type="refresh")
            await revoke_jti_async(data.get("jti"), data.get("exp"))
        except HTTPException:
            pass
    return {"logged_out": True}


@router.get("/me")
async def me(user: User = Depends(get_current_user)) -> dict[str, object]:
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "team_id": user.team_id,
    }


@router.get("/users")
async def list_users(
    _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> list[dict[str, object]]:
    users = list((await db.execute(select(User).order_by(User.created_at))).scalars().all())
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "role": u.role,
            "team_id": u.team_id,
        }
        for u in users
    ]


@router.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: CreateUserRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, object]:
    if payload.team_id is not None:
        team = (await db.execute(select(TeamRecord).where(TeamRecord.id == payload.team_id))).scalar_one_or_none()
        if team is None:
            raise HTTPException(status_code=404, detail="La escudería indicada en team_id no existe.")

    existing = (
        await db.execute(
            select(User).where((User.username == payload.username.strip()) | (User.email == payload.email.strip().lower()))
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="El usuario o email ya existe.")
    user = User(
        username=payload.username.strip(),
        email=payload.email.strip().lower(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        team_id=payload.team_id if payload.role == "MANAGER" else None,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="El usuario o email ya existe.") from exc
    await db.refresh(user)
    return {"id": user.id, "username": user.username, "email": user.email, "role": user.role, "team_id": user.team_id}

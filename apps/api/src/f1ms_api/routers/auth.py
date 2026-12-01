"""Authentication, RBAC user management, and permanent 404-locking /setup-admin router."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from f1ms_api.auth.security import (
    create_token,
    decode_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)
from f1ms_api.db.orm_models import User
from f1ms_api.db.session import get_db

router = APIRouter(prefix="/api/auth", tags=["Auth & Setup"])


class SetupAdminRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=128)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=128)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="MANAGER", pattern="^(ADMIN|MANAGER|VIEWER)$")
    team_id: str | None = None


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
    if await _admin_exists(db):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")

    user = User(
        username=payload.username.strip(),
        email=payload.email.strip().lower(),
        password_hash=hash_password(payload.password),
        role="ADMIN",
    )
    db.add(user)
    await db.commit()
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
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> dict[str, object]:
    ident = payload.username.strip()
    user = (
        await db.execute(
            select(User).where((User.username == ident) | (User.email == ident.lower()))
        )
    ).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas.")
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
    data = decode_token(payload.refresh_token, expected_type="refresh")
    user = (await db.execute(select(User).where(User.id == data["sub"]))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado.")
    return {
        "access_token": create_token(user.id, user.role, "access"),
        "refresh_token": create_token(user.id, user.role, "refresh"),
        "token_type": "bearer",
    }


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
        team_id=payload.team_id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {"id": user.id, "username": user.username, "email": user.email, "role": user.role, "team_id": user.team_id}

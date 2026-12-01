"""FastAPI application entrypoint for F1MS Modern."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from f1ms_api.auth.security import get_validated_secret_key
from f1ms_api.config import get_settings
from f1ms_api.db.session import init_db
from f1ms_api.routers import auth, championships, grand_prix, teams, ws


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_validated_secret_key()
    await init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="F1MS Modern API",
        version="1.0.0",
        description="Deterministic Formula 1 Simulation Engine, Full Team Management, Jolpica-F1 Importer & Broadcast Telemetry API.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", tags=["Health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "f1ms-modern-api"}

    app.include_router(auth.router)
    app.include_router(championships.router)
    app.include_router(teams.router)
    app.include_router(grand_prix.router)
    app.include_router(ws.router)
    return app


app = create_app()

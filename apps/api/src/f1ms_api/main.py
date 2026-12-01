"""FastAPI application entrypoint for F1MS Modern."""

from __future__ import annotations

import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from f1ms_api.auth.security import close_auth_redis, get_validated_secret_key
from f1ms_api.config import get_settings
from f1ms_api.db.session import get_engine, init_db
from f1ms_api.routers import auth, championships, grand_prix, teams, ws
from f1ms_api.services.queue_service import close_arq_pool

logger = logging.getLogger("f1ms_api.http")


class ProcessTimeMiddleware:
    """Lightweight pure-ASGI middleware adding X-Process-Time and slow-request logging."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()
        status_code = 500

        async def _send_with_timing(message: dict[str, Any]) -> None:
            nonlocal status_code
            if message.get("type") == "http.response.start":
                status_code = int(message.get("status", 200))
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                headers = list(message.get("headers", []))
                headers.append((b"x-process-time", f"{elapsed_ms:.2f}ms".encode("ascii")))
                message = {**message, "headers": headers}
                if elapsed_ms >= 500.0:
                    logger.warning(
                        "Slow HTTP %s %s -> %d (%.1fms)",
                        scope.get("method", "?"),
                        scope.get("path", ""),
                        status_code,
                        elapsed_ms,
                    )
            await send(message)

        await self.app(scope, receive, _send_with_timing)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_validated_secret_key()
    await init_db()
    yield
    await close_auth_redis()
    await close_arq_pool()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="F1MS Modern API",
        version="1.0.0",
        description="Deterministic Formula 1 Simulation Engine, Full Team Management, Jolpica-F1 Importer & Broadcast Telemetry API.",
        lifespan=lifespan,
    )
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(ProcessTimeMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", tags=["Health"])
    async def health() -> JSONResponse:
        try:
            async with get_engine().connect() as conn:
                await conn.execute(text("SELECT 1"))
            return JSONResponse({"status": "ok", "service": "f1ms-modern-api", "db": "ok"})
        except Exception as exc:
            logger.exception("Healthcheck database connectivity check failed")
            return JSONResponse(
                status_code=503,
                content={"status": "degraded", "service": "f1ms-modern-api", "db": f"error: {exc}"},
            )

    app.include_router(auth.router)
    app.include_router(championships.router)
    app.include_router(teams.router)
    app.include_router(grand_prix.router)
    app.include_router(ws.router)
    return app


app = create_app()

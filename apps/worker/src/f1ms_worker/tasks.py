"""Async ARQ Worker tasks for background Grand Prix simulations."""

from __future__ import annotations

from typing import Any

from arq.connections import RedisSettings
from f1ms_api.config import get_settings
from f1ms_api.db.session import get_session_factory, init_db
from f1ms_api.services.gp_service import simulate_gp_race


async def simulate_grand_prix_job(
    ctx: dict[str, Any], gp_id: str, commentary_density: str = "BALANCED"
) -> dict[str, Any]:
    """Idempotent ARQ job that simulates a Grand Prix and returns its security seal."""
    await init_db()
    async with get_session_factory()() as db:
        gp = await simulate_gp_race(db, gp_id, commentary_density=commentary_density)
        return {"gp_id": gp.id, "status": gp.status, "security_seal": gp.security_seal}


def get_worker_redis_settings() -> RedisSettings:
    """Resolve RedisSettings lazily from current runtime environment variables."""
    return RedisSettings.from_dsn(get_settings().redis_url)


class _DynamicWorkerSettingsMeta(type):
    @property
    def redis_settings(cls) -> RedisSettings:
        return get_worker_redis_settings()


class WorkerSettings(metaclass=_DynamicWorkerSettingsMeta):
    functions = [simulate_grand_prix_job]

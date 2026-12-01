"""Async Redis/ARQ job queue helpers for offloaded Grand Prix simulations."""

from __future__ import annotations

from typing import Any

from arq import create_pool
from arq.connections import ArqRedis, RedisSettings
from arq.jobs import Job

from f1ms_api.config import get_settings

_arq_pool: ArqRedis | None = None


async def get_arq_pool() -> ArqRedis:
    """Return a shared ARQ Redis connection pool, creating it lazily on first use."""
    global _arq_pool
    if _arq_pool is None:
        settings = get_settings()
        _arq_pool = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    return _arq_pool


async def close_arq_pool() -> None:
    """Close the shared ARQ Redis pool (called on FastAPI shutdown or test teardown)."""
    global _arq_pool
    if _arq_pool is not None:
        await _arq_pool.aclose()
        _arq_pool = None


async def enqueue_gp_simulation(
    gp_id: str, commentary_density: str = "BALANCED"
) -> dict[str, Any]:
    """Enqueue an idempotent Grand Prix simulation job in ARQ/Redis."""
    pool = await get_arq_pool()
    job_id = f"f1ms-sim-gp-{gp_id}"
    job = await pool.enqueue_job(
        "simulate_grand_prix_job",
        gp_id,
        commentary_density,
        _job_id=job_id,
    )
    return {
        "job_id": job.job_id if job is not None else job_id,
        "gp_id": gp_id,
        "status": "QUEUED",
        "commentary_density": commentary_density,
        "deduplicated": job is None,
    }


async def get_gp_job_status(job_id: str) -> dict[str, Any]:
    """Inspect status and optional result of an ARQ Grand Prix simulation job."""
    pool = await get_arq_pool()
    job = Job(job_id=job_id, redis=pool)
    job_status = await job.status()
    info = await job.info()
    result_info = await job.result_info()
    return {
        "job_id": job_id,
        "status": job_status.value if hasattr(job_status, "value") else str(job_status),
        "enqueue_time": info.enqueue_time.isoformat() if info and info.enqueue_time else None,
        "success": result_info.success if result_info else None,
        "result": result_info.result if (result_info and result_info.success) else None,
        "error": str(result_info.result) if (result_info and not result_info.success) else None,
    }

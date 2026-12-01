"""Worker idempotency and anti-resimulation tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from f1ms_api.config import get_settings
from f1ms_api.db.session import dispose_engine, get_session_factory, init_db
from f1ms_api.routers.championships import _persist_imported_bundle
from f1ms_importers import get_offline_season_preset
from f1ms_worker.tasks import WorkerSettings, simulate_grand_prix_job
from fastapi import HTTPException
from sqlalchemy import select


async def test_worker_job_simulates_once_and_blocks_repeat(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_file = tmp_path / "worker_test.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    await dispose_engine()
    await init_db()

    from f1ms_api.db.orm_models import GrandPrixRecord

    async with get_session_factory()() as db:
        bundle = get_offline_season_preset(2025)
        info = await _persist_imported_bundle(db, bundle, "Worker Champ", max_rounds=3)
        gp = (
            await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.championship_id == info["id"]).order_by(GrandPrixRecord.round_number))
        ).scalars().first()
        assert gp is not None
        gp_id = gp.id

    res = await simulate_grand_prix_job({}, gp_id)
    assert res["status"] == "FINISHED"
    assert res["security_seal"].startswith("F1MS-SEAL-")

    with pytest.raises(HTTPException) as exc_info:
        await simulate_grand_prix_job({}, gp_id)
    assert exc_info.value.status_code == 409

    # WorkerSettings.redis_settings resolves lazily at access time instead of import time
    monkeypatch.setenv("REDIS_URL", "redis://custom-redis-host:6380/2")
    get_settings.cache_clear()
    rs = WorkerSettings.redis_settings
    assert rs.host == "custom-redis-host" and rs.port == 6380 and rs.database == 2

    await dispose_engine()
    get_settings.cache_clear()

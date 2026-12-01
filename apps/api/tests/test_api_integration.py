"""End-to-end integration tests for F1MS Modern FastAPI backend."""

from __future__ import annotations

from pathlib import Path

import pytest
from f1ms_api.config import get_settings
from f1ms_api.db.session import dispose_engine, init_db, reset_engine
from f1ms_api.main import create_app
from f1ms_api.routers.auth import reset_auth_runtime_state
from httpx import ASGITransport, AsyncClient


@pytest.fixture
async def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_f1ms.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    reset_auth_runtime_state()
    await dispose_engine()
    await init_db()
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await dispose_engine()
    reset_auth_runtime_state()
    get_settings.cache_clear()


async def test_full_f1ms_api_lifecycle(client: AsyncClient) -> None:
    # 1. Setup-admin first boot + permanent 404 lock
    st = await client.get("/api/auth/setup-status")
    assert st.status_code == 200 and st.json()["needs_setup"] is True

    setup = await client.post(
        "/api/auth/setup-admin",
        json={"username": "boss", "email": "boss@f1ms.local", "password": "SuperPassword123"},
    )
    assert setup.status_code == 201
    admin_token = setup.json()["access_token"]
    admin_hdr = {"Authorization": f"Bearer {admin_token}"}

    # Locked permanently with 404
    assert (await client.get("/api/auth/setup-admin")).status_code == 404
    assert (
        await client.post(
            "/api/auth/setup-admin",
            json={"username": "evil", "email": "evil@f1ms.local", "password": "SuperPassword123"},
        )
    ).status_code == 404

    # 2. Circuits catalog (64 tracks: 2000-2026 F1 + FIA Grade 1 + 14 USA/Canada ovals with metadata & SVG)
    circs = await client.get("/api/circuits")
    assert circs.status_code == 200 and len(circs.json()) == 64
    cats = {c["category"] for c in circs.json()}
    assert {"F1_CURRENT", "F1_2000_2025", "GRADE_1_NON_F1", "OVAL_NA"} == cats
    assert any(c["slug"] == "madring" for c in circs.json())
    assert any(c["slug"] == "motorland-aragon" and c["category"] == "GRADE_1_NON_F1" for c in circs.json())
    assert any(c["slug"] == "indianapolis-oval" and c["category"] == "OVAL_NA" and c["drs_zones"] == 0 for c in circs.json())
    assert any(c["slug"] == "sanair" and c["country"] == "Canada" and c["category"] == "OVAL_NA" for c in circs.json())

    # 3. Import offline 2025 season (10 teams, full 7-role staff, 6 rounds)
    imp = await client.post(
        "/api/championships/import-season",
        headers=admin_hdr,
        json={"season_year": 2025, "name": "Campeonato Test F1", "offline_only": True, "max_rounds": 4},
    )
    assert imp.status_code == 201
    champ_id = imp.json()["id"]
    assert imp.json()["teams_created"] == 10

    ov = await client.get(f"/api/championships/{champ_id}/overview")
    assert ov.status_code == 200
    calendar = ov.json()["calendar"]
    assert len(calendar) == 4
    gp1_id = calendar[0]["id"]

    teams_res = await client.get(f"/api/teams?championship_id={champ_id}")
    teams = teams_res.json()
    fer = next(t for t in teams if t["code"] == "FER")
    mcl = next(t for t in teams if t["code"] == "MCL")

    # 4. Pre-session strategy secrecy test (create a Manager for MCL trying to spy FER)
    mgr = await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={
            "username": "mcl_boss",
            "email": "mcl@f1ms.local",
            "password": "ManagerPassword123",
            "role": "MANAGER",
            "team_id": mcl["id"],
        },
    )
    assert mgr.status_code == 201
    mgr_login = await client.post("/api/auth/login", json={"username": "mcl_boss", "password": "ManagerPassword123"})
    mgr_hdr = {"Authorization": f"Bearer {mgr_login.json()['access_token']}"}

    # Rival cannot read FER strategy pre-GP
    spy = await client.get(f"/api/grand-prix/{gp1_id}/strategy/{fer['id']}", headers=mgr_hdr)
    assert spy.status_code == 403

    # Manager can edit MCL strategy via *str.txt AST
    raw_str = (
        "TEAM MCL\n"
        "CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,62,54,58,60\n"
        "CAR 2 PIA | START_TYRE Soft | PACE Push | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 58,60,52,58,62\n"
        "IF SAFETY_CAR == TRUE AND LAP >= 12 THEN ONCE PIT CAR 1 Hard\n"
        "IF TYRE_WEAR >= 70 AND LAP < TOTAL_LAPS - 4 THEN PIT CAR 2 Hard\n"
    )
    put_strat = await client.put(
        f"/api/grand-prix/{gp1_id}/strategy/{mcl['id']}",
        headers=mgr_hdr,
        json={"raw_text": raw_str},
    )
    assert put_strat.status_code == 200

    # 5. R&D (Works vs Customer), Pit Crew training, PU replacement, Scouting
    # Customer MCL blocked from upgrading core works ICE
    bad_dev = await client.post(
        f"/api/teams/{mcl['id']}/develop",
        headers=mgr_hdr,
        json={"target_category": "POWER_UNIT", "part_name": "ice", "kind": "DESIGN", "engineers_assigned": 5},
    )
    assert bad_dev.status_code == 400

    # Customer MCL upgrades front_wing with ATR hours
    ok_dev = await client.post(
        f"/api/teams/{mcl['id']}/develop",
        headers=mgr_hdr,
        json={"target_category": "CAR", "part_name": "front_wing", "kind": "DESIGN", "engineers_assigned": 6, "atr_hours": 10, "cfd_runs": 4},
    )
    assert ok_dev.status_code == 200 and ok_dev.json()["outcome"]["rating_gain"] > 0

    # Pit Crew training by Sporting Director
    pit_tr = await client.post(
        f"/api/teams/{mcl['id']}/pit-crew/train",
        headers=mgr_hdr,
        json={"focus": "SPEED"},
    )
    assert pit_tr.status_code == 200

    # Scouting & hiring a candidate
    pool = (await client.get(f"/api/championships/{champ_id}/scouting?team_id={mcl['id']}", headers=mgr_hdr)).json()
    assert len(pool) >= 10
    cand_id = pool[0]["id"]
    scout_res = await client.post(f"/api/teams/{mcl['id']}/scouting/scout/{cand_id}", headers=mgr_hdr)
    assert scout_res.status_code == 200 and scout_res.json()["true_overall"] is not None

    # 6. Flexible GP flow: Practice -> Qualifying -> Race + Anti-Fraud Seal
    fp = await client.post(f"/api/grand-prix/{gp1_id}/simulate-practice", headers=admin_hdr)
    assert fp.status_code == 200 and len(fp.json()["practice"]) == 20

    qualy = await client.post(f"/api/grand-prix/{gp1_id}/simulate-qualifying", headers=admin_hdr)
    assert qualy.status_code == 200 and len(qualy.json()["qualifying"]["entries"]) == 20

    race = await client.post(f"/api/grand-prix/{gp1_id}/simulate-race", headers=admin_hdr)
    assert race.status_code == 200 and race.json()["security_seal"].startswith("F1MS-SEAL-")

    # Re-simulation MUST be blocked with HTTP 409
    resim = await client.post(f"/api/grand-prix/{gp1_id}/simulate-race", headers=admin_hdr)
    assert resim.status_code == 409

    # Integrity audit + .txt report verification
    audit = await client.get(f"/api/grand-prix/{gp1_id}/verify-integrity")
    assert audit.status_code == 200 and audit.json()["verified"] is True
    assert audit.json()["blocked_resim_attempts"] == 1

    txt = (await client.get(f"/api/grand-prix/{gp1_id}/export-report-txt")).text
    assert "F1MS SECURITY SEAL" in txt
    txt_check = await client.post(f"/api/grand-prix/{gp1_id}/verify-txt", json={"txt_report": txt})
    assert txt_check.status_code == 200 and txt_check.json()["authentic"] is True

    # 7. Standings updated & Season Rollover
    ov2 = (await client.get(f"/api/championships/{champ_id}/overview")).json()
    assert ov2["wdc"][0]["points"] >= 25
    assert ov2["wcc"][0]["points"] >= 25

    roll = await client.post(
        f"/api/championships/{champ_id}/rollover",
        headers=admin_hdr,
        json={"regulation_change_severity": 0.15},
    )
    assert roll.status_code == 200 and roll.json()["new_season_year"] == 2026


async def _bootstrap_admin_and_champ(client: AsyncClient) -> tuple[dict[str, str], str, list[dict], list[dict]]:
    setup = await client.post(
        "/api/auth/setup-admin",
        json={"username": "boss", "email": "boss@f1ms.local", "password": "SuperPassword123"},
    )
    assert setup.status_code == 201
    admin_hdr = {"Authorization": f"Bearer {setup.json()['access_token']}"}
    imp = await client.post(
        "/api/championships/import-season",
        headers=admin_hdr,
        json={"season_year": 2025, "name": "Test Season", "offline_only": True, "max_rounds": 3},
    )
    assert imp.status_code == 201
    champ_id = imp.json()["id"]
    ov = (await client.get(f"/api/championships/{champ_id}/overview")).json()
    teams = (await client.get(f"/api/teams?championship_id={champ_id}")).json()
    return admin_hdr, champ_id, ov["calendar"], teams


async def test_post_practice_setup_adjustment_updates_qualifying_confidence(client: AsyncClient) -> None:
    admin_hdr, _, calendar, teams = await _bootstrap_admin_and_champ(client)
    gp_id = calendar[0]["id"]
    mcl = next(t for t in teams if t["code"] == "MCL")

    # 1. Submit intentionally terrible setup (0,0,0,0,0) before Practice
    bad_setup_str = (
        "TEAM MCL\n"
        "CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 0,0,0,0,0\n"
        "CAR 2 PIA | START_TYRE Soft | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 0,0,0,0,0\n"
    )
    assert (
        await client.put(f"/api/grand-prix/{gp_id}/strategy/{mcl['id']}", headers=admin_hdr, json={"raw_text": bad_setup_str})
    ).status_code == 200

    fp1 = await client.post(f"/api/grand-prix/{gp_id}/simulate-practice", headers=admin_hdr)
    assert fp1.status_code == 200
    nor_fp1 = next(r for r in fp1.json()["practice"] if r["driver_code"] == "NOR")
    low_conf = nor_fp1["setup_confidence"]

    # 2. Tune setup close to Race Engineer's suggested ranges after Practice
    mid = [int((p["suggested_min"] + p["suggested_max"]) // 2) for p in nor_fp1["parameters"]]
    tuned_str = (
        "TEAM MCL\n"
        f"CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Push | FUEL 104.0 | SETUP {','.join(map(str, mid))}\n"
        f"CAR 2 PIA | START_TYRE Soft | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP {','.join(map(str, mid))}\n"
    )
    assert (
        await client.put(f"/api/grand-prix/{gp_id}/strategy/{mcl['id']}", headers=admin_hdr, json={"raw_text": tuned_str})
    ).status_code == 200

    # 3. Run Qualifying -> MUST re-evaluate updated setup & reflect higher setup_confidence!
    qualy = await client.post(f"/api/grand-prix/{gp_id}/simulate-qualifying", headers=admin_hdr)
    assert qualy.status_code == 200
    gp_after_qualy = (await client.get(f"/api/grand-prix/{gp_id}", headers=admin_hdr)).json()
    nor_after = next(r for r in gp_after_qualy["practice"] if r["driver_code"] == "NOR")
    assert nor_after["setup_confidence"] > low_conf + 25.0

    # Practice is locked once Qualifying has completed (Parc Ferme)
    fp_locked = await client.post(f"/api/grand-prix/{gp_id}/simulate-practice", headers=admin_hdr)
    assert fp_locked.status_code == 409


async def test_scouting_rbac_budget_guard_and_duplicate_team_import(client: AsyncClient) -> None:
    from f1ms_api.db.orm_models import TeamRecord
    from f1ms_api.db.session import get_session_factory
    from sqlalchemy import select

    admin_hdr, champ_id, _, teams = await _bootstrap_admin_and_champ(client)
    fer = next(t for t in teams if t["code"] == "FER")
    mcl = next(t for t in teams if t["code"] == "MCL")

    # Create MANAGER for MCL and VIEWER
    await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={"username": "mcl_mgr", "email": "mcl@f1ms.local", "password": "Password123", "role": "MANAGER", "team_id": mcl["id"]},
    )
    await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={"username": "fan_view", "email": "fan@f1ms.local", "password": "Password123", "role": "VIEWER", "team_id": None},
    )
    mcl_tok = (await client.post("/api/auth/login", json={"username": "mcl_mgr", "password": "Password123"})).json()["access_token"]
    view_tok = (await client.post("/api/auth/login", json={"username": "fan_view", "password": "Password123"})).json()["access_token"]
    mcl_hdr = {"Authorization": f"Bearer {mcl_tok}"}
    view_hdr = {"Authorization": f"Bearer {view_tok}"}

    # Admin scouts a candidate for FER
    pool_admin = (await client.get(f"/api/championships/{champ_id}/scouting", headers=admin_hdr)).json()
    cand_id = pool_admin[0]["id"]
    sc = await client.post(f"/api/teams/{fer['id']}/scouting/scout/{cand_id}", headers=admin_hdr)
    assert sc.status_code == 200 and sc.json()["cost_usd"] > 0

    # MCL manager CANNOT spy on FER's scouted intelligence via ?team_id=<fer_id>
    spy = await client.get(f"/api/championships/{champ_id}/scouting?team_id={fer['id']}", headers=mcl_hdr)
    assert spy.status_code == 403

    # MCL manager querying own pool does NOT see FER's scouted candidate revealed
    own_pool = (await client.get(f"/api/championships/{champ_id}/scouting", headers=mcl_hdr)).json()
    target_row = next(c for c in own_pool if c["id"] == cand_id)
    assert target_row["scouted"] is False and target_row["true_overall"] is None

    # VIEWER cannot pass team_id (403) and sees hidden pool without team_id
    assert (await client.get(f"/api/championships/{champ_id}/scouting?team_id={fer['id']}", headers=view_hdr)).status_code == 403
    v_pool = (await client.get(f"/api/championships/{champ_id}/scouting", headers=view_hdr)).json()
    assert all(c["scouted"] is False and c["true_overall"] is None for c in v_pool)

    # Budget guard: bankrupt MCL cannot scout for free (HTTP 400)
    async with get_session_factory()() as db:
        rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == mcl["id"]))).scalar_one()
        rec.budget_usd = 50_000
        await db.commit()
    broke_scout = await client.post(f"/api/teams/{mcl['id']}/scouting/scout/{cand_id}", headers=mcl_hdr)
    assert broke_scout.status_code == 400

    # Duplicate team import returns 409 Conflict instead of 500
    fer_txt = (await client.get(f"/api/teams/{fer['id']}/export-txt", headers=admin_hdr)).text
    dup = await client.post(
        "/api/teams/import-txt-commit",
        headers=admin_hdr,
        json={"championship_id": champ_id, "raw_text": fer_txt},
    )
    assert dup.status_code == 409


async def test_rollover_archives_history_and_cleans_season_state(client: AsyncClient) -> None:
    from f1ms_api.db.orm_models import ScoutPoolEntry, StrategySubmission
    from f1ms_api.db.session import get_session_factory
    from sqlalchemy import select

    admin_hdr, champ_id, calendar, teams = await _bootstrap_admin_and_champ(client)
    gp1_id = calendar[0]["id"]
    mcl = next(t for t in teams if t["code"] == "MCL")

    # Submit a strategy, simulate GP1, and add an extra PU grid penalty on GP2
    await client.post(f"/api/grand-prix/{gp1_id}/strategies/autofix", headers=admin_hdr)
    race = await client.post(f"/api/grand-prix/{gp1_id}/simulate-race", headers=admin_hdr)
    assert race.status_code == 200
    for _ in range(4):
        await client.post(f"/api/teams/{mcl['id']}/pu/install", headers=admin_hdr, json={"seat": 1, "component": "ice"})
    mcl_before = (await client.get(f"/api/teams/{mcl['id']}")).json()
    assert mcl_before["pending_grid_penalties"].get("1", 0) > 0

    # Execute rollover
    roll = await client.post(
        f"/api/championships/{champ_id}/rollover",
        headers=admin_hdr,
        json={"regulation_change_severity": 0.15},
    )
    assert roll.status_code == 200
    assert roll.json()["archived_season_id"]

    # Season archive is persisted and queryable
    hist = (await client.get(f"/api/championships/{champ_id}/history")).json()
    assert len(hist) == 1
    assert hist[0]["season_year"] == 2025
    assert hist[0]["completed_rounds"] == 1
    assert hist[0]["champion_driver_code"] is not None
    assert hist[0]["champion_team_code"] is not None

    # Strategies, pending penalties, GP metadata, and old scouting entries were cleaned
    gp1_reset = (await client.get(f"/api/grand-prix/{gp1_id}")).json()
    assert gp1_reset["status"] == "SCHEDULED"
    assert gp1_reset["weather_summary"] is None
    assert gp1_reset["fastest_lap_driver"] is None
    assert gp1_reset["driver_of_the_day"] is None

    mcl_after = (await client.get(f"/api/teams/{mcl['id']}")).json()
    assert mcl_after["pending_grid_penalties"] == {}

    async with get_session_factory()() as db:
        subs = list((await db.execute(select(StrategySubmission))).scalars().all())
        pool = list((await db.execute(select(ScoutPoolEntry).where(ScoutPoolEntry.championship_id == champ_id))).scalars().all())
    assert len(subs) == 0
    assert len(pool) == 16


async def test_auth_refresh_and_async_arq_enqueue(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    setup = await client.post(
        "/api/auth/setup-admin",
        json={"username": "boss", "email": "boss@f1ms.local", "password": "SuperPassword123"},
    )
    assert setup.status_code == 201
    access_tok = setup.json()["access_token"]
    refresh_tok = setup.json()["refresh_token"]
    admin_hdr = {"Authorization": f"Bearer {access_tok}"}

    # Refresh works with refresh_token and rejects access_token
    ok_ref = await client.post("/api/auth/refresh", json={"refresh_token": refresh_tok})
    assert ok_ref.status_code == 200 and ok_ref.json()["access_token"]
    bad_ref = await client.post("/api/auth/refresh", json={"refresh_token": access_tok})
    assert bad_ref.status_code == 401

    imp = await client.post(
        "/api/championships/import-season",
        headers=admin_hdr,
        json={"season_year": 2025, "name": "ARQ Test", "offline_only": True, "max_rounds": 3},
    )
    champ_id = imp.json()["id"]
    gp_id = (await client.get(f"/api/championships/{champ_id}/overview")).json()["calendar"][0]["id"]

    # Mock ARQ enqueue & job inspection
    from f1ms_api.routers import grand_prix as gp_router

    async def fake_enqueue(gid: str, commentary_density: str = "BALANCED") -> dict:
        return {
            "job_id": f"f1ms-sim-gp-{gid}",
            "gp_id": gid,
            "status": "QUEUED",
            "commentary_density": commentary_density,
            "deduplicated": False,
        }

    async def fake_status(jid: str) -> dict:
        return {"job_id": jid, "status": "complete", "success": True, "result": {"gp_id": gp_id, "status": "FINISHED"}}

    monkeypatch.setattr(gp_router, "enqueue_gp_simulation", fake_enqueue)
    monkeypatch.setattr(gp_router, "get_gp_job_status", fake_status)

    enq = await client.post(f"/api/grand-prix/{gp_id}/simulate-race-async", headers=admin_hdr)
    assert enq.status_code == 202 and enq.json()["status"] == "QUEUED"
    job_id = enq.json()["job_id"]

    st = await client.get(f"/api/grand-prix/jobs/{job_id}", headers=admin_hdr)
    assert st.status_code == 200 and st.json()["status"] == "complete"

    # Simulate Redis down -> graceful 503
    async def broken_enqueue(_: str) -> dict:
        raise ConnectionError("Redis refused")

    monkeypatch.setattr(gp_router, "enqueue_gp_simulation", broken_enqueue)
    down = await client.post(f"/api/grand-prix/{gp_id}/simulate-race-async", headers=admin_hdr)
    assert down.status_code == 503

    # Finished GP still enforces 409 anti-fraud block on async endpoint too
    await client.post(f"/api/grand-prix/{gp_id}/simulate-race", headers=admin_hdr)
    blocked = await client.post(f"/api/grand-prix/{gp_id}/simulate-race-async", headers=admin_hdr)
    assert blocked.status_code == 409


def test_websocket_live_replay_streaming(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi.testclient import TestClient

    db_file = tmp_path / "ws_f1ms.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    reset_engine()

    app = create_app()
    with TestClient(app) as tc:
        setup = tc.post(
            "/api/auth/setup-admin",
            json={"username": "ws_boss", "email": "ws@f1ms.local", "password": "SuperPassword123"},
        )
        hdr = {"Authorization": f"Bearer {setup.json()['access_token']}"}
        imp = tc.post(
            "/api/championships/import-season",
            headers=hdr,
            json={"season_year": 2025, "name": "WS Test", "offline_only": True, "max_rounds": 3},
        )
        champ_id = imp.json()["id"]
        gp_id = tc.get(f"/api/championships/{champ_id}/overview").json()["calendar"][0]["id"]

        # Un-simulated GP sends an error message
        with tc.websocket_connect(f"/ws/grand-prix/{gp_id}?speed=instant") as ws:
            err_msg = ws.receive_json()
            assert err_msg["type"] == "error"

        # Simulate race, then stream full replay
        race = tc.post(f"/api/grand-prix/{gp_id}/simulate-race", headers=hdr).json()
        with tc.websocket_connect(f"/ws/grand-prix/{gp_id}?speed=instant") as ws:
            init_msg = ws.receive_json()
            assert init_msg["type"] == "init"
            assert init_msg["total_laps"] > 0
            lap_count = 0
            complete_msg = None
            while True:
                msg = ws.receive_json()
                if msg["type"] == "lap":
                    lap_count += 1
                elif msg["type"] == "complete":
                    complete_msg = msg
                    break
            assert lap_count == init_msg["total_laps"]
            assert complete_msg is not None and complete_msg["security_seal"] == race["security_seal"]

    reset_engine()
    get_settings.cache_clear()


def test_alembic_upgrade_head_on_fresh_sqlite(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import sqlite3

    from alembic import command
    from alembic.config import Config

    db_file = tmp_path / "alembic_test.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    get_settings.cache_clear()

    repo_root = Path(__file__).resolve().parents[3]
    alembic_ini = repo_root / "apps" / "api" / "alembic.ini"
    cfg = Config(str(alembic_ini))
    cfg.set_main_option("sqlalchemy.url", db_url)
    command.upgrade(cfg, "head")

    with sqlite3.connect(db_file) as conn:
        tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}

    expected = {
        "users",
        "championships",
        "teams",
        "grand_prix",
        "strategy_submissions",
        "dev_projects",
        "scout_pool",
        "season_archives",
        "alembic_version",
    }
    assert expected.issubset(tables)
    get_settings.cache_clear()


async def test_security_exploits_blocked_and_practice_secrecy_enforced(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from f1ms_api.auth.security import get_validated_secret_key

    # 1. Production secret validator rejects placeholder & low-entropy secrets
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_SECRET_KEY", "replace-me-with-32plus-char-random-secret-key-before-prod")
    get_settings.cache_clear()
    with pytest.raises(RuntimeError):
        get_validated_secret_key()

    monkeypatch.setenv("APP_SECRET_KEY", "a" * 48)
    get_settings.cache_clear()
    with pytest.raises(RuntimeError):
        get_validated_secret_key()

    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.delenv("APP_SECRET_KEY", raising=False)
    get_settings.cache_clear()

    admin_hdr, champ_id, calendar, teams = await _bootstrap_admin_and_champ(client)
    gp_id = calendar[0]["id"]
    mcl = next(t for t in teams if t["code"] == "MCL")
    fer = next(t for t in teams if t["code"] == "FER")

    await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={"username": "mcl_tp", "email": "mcl_tp@f1ms.local", "password": "Password123", "role": "MANAGER", "team_id": mcl["id"]},
    )
    await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={"username": "viewer1", "email": "v1@f1ms.local", "password": "Password123", "role": "VIEWER", "team_id": None},
    )
    mcl_tok = (await client.post("/api/auth/login", json={"username": "mcl_tp", "password": "Password123"})).json()["access_token"]
    view_tok = (await client.post("/api/auth/login", json={"username": "viewer1", "password": "Password123"})).json()["access_token"]
    mcl_hdr = {"Authorization": f"Bearer {mcl_tok}"}
    view_hdr = {"Authorization": f"Bearer {view_tok}"}

    # 2. Customer R&D attribute mutation exploit (is_works_manufacturer) is blocked with 422
    exploit = await client.post(
        f"/api/teams/{mcl['id']}/develop",
        headers=mcl_hdr,
        json={"target_category": "POWER_UNIT", "part_name": "is_works_manufacturer", "kind": "DESIGN", "engineers_assigned": 3},
    )
    assert exploit.status_code == 422
    mcl_check = (await client.get(f"/api/teams/{mcl['id']}")).json()
    assert mcl_check["power_unit"]["is_works_manufacturer"] is False

    # 3. Negative grid_penalties cheat in strategy JSON is stripped; malformed JSON returns 400
    bad_strat = await client.put(
        f"/api/grand-prix/{gp_id}/strategy/{mcl['id']}",
        headers=mcl_hdr,
        json={"strategy": {"car_plans": {"1": {"driver_code": "NOR", "start_compound": "HyperSoft"}}}},
    )
    assert bad_strat.status_code == 400

    cheat_strat = await client.put(
        f"/api/grand-prix/{gp_id}/strategy/{mcl['id']}",
        headers=mcl_hdr,
        json={
            "strategy": {
                "team_code": "MCL",
                "car_plans": {
                    "1": {"driver_code": "NOR", "start_compound": "Medium", "pace": "Standard", "ers": "Neutral", "engine": "Standard", "fuel_load_kg": 104, "setup": {"front_wing_angle": 60, "rear_wing_angle": 60, "camber_stability": 55, "suspension_height": 55, "differential_brakes": 55}},
                    "2": {"driver_code": "PIA", "start_compound": "Soft", "pace": "Standard", "ers": "Neutral", "engine": "Standard", "fuel_load_kg": 104, "setup": {"front_wing_angle": 60, "rear_wing_angle": 60, "camber_stability": 55, "suspension_height": 55, "differential_brakes": 55}},
                },
                "raw_orders": [],
                "grid_penalties": {"1": -100, "2": -99},
            }
        },
    )
    assert cheat_strat.status_code == 200
    assert cheat_strat.json()["strategy"]["grid_penalties"] == {}

    # 4. Pre-session secrecy on GET /api/grand-prix/{gp_id} after Practice
    await client.post(f"/api/grand-prix/{gp_id}/simulate-practice", headers=admin_hdr)

    anon_gp = (await client.get(f"/api/grand-prix/{gp_id}")).json()
    assert anon_gp["practice"] == []

    viewer_gp = (await client.get(f"/api/grand-prix/{gp_id}", headers=view_hdr)).json()
    assert viewer_gp["practice"] == []

    mgr_gp = (await client.get(f"/api/grand-prix/{gp_id}", headers=mcl_hdr)).json()
    assert len(mgr_gp["practice"]) == 2
    assert all(p["team_code"] == "MCL" for p in mgr_gp["practice"])

    admin_gp = (await client.get(f"/api/grand-prix/{gp_id}", headers=admin_hdr)).json()
    assert len(admin_gp["practice"]) == 20

    # 5. Parc Ferme: after Qualifying, editing strategy preserves locked setup
    await client.post(f"/api/grand-prix/{gp_id}/simulate-qualifying", headers=admin_hdr)
    pf_edit = await client.put(
        f"/api/grand-prix/{gp_id}/strategy/{mcl['id']}",
        headers=mcl_hdr,
        json={
            "strategy": {
                "team_code": "MCL",
                "car_plans": {
                    "1": {"driver_code": "NOR", "start_compound": "Hard", "pace": "Push", "ers": "Neutral", "engine": "Standard", "fuel_load_kg": 104, "setup": {"front_wing_angle": 1, "rear_wing_angle": 1, "camber_stability": 1, "suspension_height": 1, "differential_brakes": 1}},
                    "2": {"driver_code": "PIA", "start_compound": "Medium", "pace": "Standard", "ers": "Neutral", "engine": "Standard", "fuel_load_kg": 104, "setup": {"front_wing_angle": 1, "rear_wing_angle": 1, "camber_stability": 1, "suspension_height": 1, "differential_brakes": 1}},
                },
                "raw_orders": [],
            }
        },
    )
    assert pf_edit.status_code == 200
    assert pf_edit.json()["strategy"]["car_plans"]["1"]["setup"]["front_wing_angle"] == 60
    assert pf_edit.json()["strategy"]["car_plans"]["1"]["start_compound"] == "Hard"

    # Cross-championship strategy submission rejected with 400
    imp2 = await client.post(
        "/api/championships/import-season",
        headers=admin_hdr,
        json={"season_year": 2005, "name": "Other Champ", "offline_only": True, "max_rounds": 3},
    )
    gp_other = (await client.get(f"/api/championships/{imp2.json()['id']}/overview")).json()["calendar"][0]["id"]
    cross = await client.get(f"/api/grand-prix/{gp_other}/strategy/{fer['id']}", headers=admin_hdr)
    assert cross.status_code == 400


async def test_concurrency_driver_code_uniqueness_rules_preserve_and_user_validation(
    client: AsyncClient,
) -> None:
    import asyncio

    from f1ms_api.db.orm_models import GrandPrixRecord, ScoutPoolEntry
    from f1ms_api.db.session import get_session_factory
    from sqlalchemy import select

    # 1. Concurrent /setup-admin allows ONLY ONE 201 and locks the second with 404
    r1, r2 = await asyncio.gather(
        client.post(
            "/api/auth/setup-admin",
            json={"username": "admin1", "email": "a1@f1ms.local", "password": "SuperPassword123"},
        ),
        client.post(
            "/api/auth/setup-admin",
            json={"username": "admin2", "email": "a2@f1ms.local", "password": "SuperPassword123"},
        ),
    )
    codes = sorted([r1.status_code, r2.status_code])
    assert codes == [201, 404]
    winner_res = r1 if r1.status_code == 201 else r2
    admin_hdr = {"Authorization": f"Bearer {winner_res.json()['access_token']}"}

    # 2. Create user rejects nonexistent team_id with 404
    bad_user = await client.post(
        "/api/auth/users",
        headers=admin_hdr,
        json={"username": "ghost_tp", "email": "ghost@f1ms.local", "password": "Password123", "role": "MANAGER", "team_id": "nonexistent-team"},
    )
    assert bad_user.status_code == 404

    # 3. Rules update with same era preserves custom race_points
    imp = await client.post(
        "/api/championships/import-season",
        headers=admin_hdr,
        json={"season_year": 2025, "name": "Rules Test", "offline_only": True, "max_rounds": 3},
    )
    champ_id = imp.json()["id"]
    custom_pts = [30, 20, 15, 10, 8, 6, 4, 3, 2, 1]
    u1 = await client.put(
        f"/api/championships/{champ_id}/rules",
        headers=admin_hdr,
        json={"race_points": custom_pts},
    )
    assert u1.status_code == 200 and u1.json()["rules"]["race_points"] == custom_pts
    u2 = await client.put(
        f"/api/championships/{champ_id}/rules",
        headers=admin_hdr,
        json={"era": "F1_2024_2026", "drs_enabled": False},
    )
    assert u2.status_code == 200
    assert u2.json()["rules"]["race_points"] == custom_pts
    assert u2.json()["rules"]["drs_enabled"] is False

    # 4. Hiring a driver with colliding surname ("Bortoleto" -> BOR already in SAU) assigns unique code
    teams = (await client.get(f"/api/teams?championship_id={champ_id}")).json()
    mcl = next(t for t in teams if t["code"] == "MCL")
    fer = next(t for t in teams if t["code"] == "FER")
    async with get_session_factory()() as db:
        cand = ScoutPoolEntry(
            championship_id=champ_id,
            candidate_code="cand-collision",
            category="DRIVER",
            name="Lucas Bortoleto",
            nationality="BRA",
            age=20,
            series="F2",
            estimated_overall=80,
            true_overall=82,
            potential=92,
            salary_demand_usd=1_000_000,
            attributes_json="{}",
            scouted_by_json="[]",
        )
        db.add(cand)
        await db.commit()
        await db.refresh(cand)
        cand_id = cand.id

    # Concurrent double-hire attempt: only ONE team succeeds!
    h1, h2 = await asyncio.gather(
        client.post(f"/api/teams/{mcl['id']}/scouting/hire/{cand_id}", headers=admin_hdr, json={"target_seat": 2}),
        client.post(f"/api/teams/{fer['id']}/scouting/hire/{cand_id}", headers=admin_hdr, json={"target_seat": 2}),
    )
    statuses = sorted([h1.status_code, h2.status_code])
    assert statuses[0] == 200 and statuses[1] in (404, 409)
    hired_team = (h1 if h1.status_code == 200 else h2).json()["team"]
    new_drv = next(d for d in hired_team["drivers"] if d["name"] == "Lucas Bortoleto")
    assert new_drv["code"] != "BOR"

    # 5. GP locked in SIMULATING status rejects concurrent race simulation with 409
    gp_id = (await client.get(f"/api/championships/{champ_id}/overview")).json()["calendar"][0]["id"]
    async with get_session_factory()() as db:
        gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one()
        gp.status = "SIMULATING"
        await db.commit()
    locked_sync = await client.post(f"/api/grand-prix/{gp_id}/simulate-race", headers=admin_hdr)
    assert locked_sync.status_code == 409
    locked_async = await client.post(f"/api/grand-prix/{gp_id}/simulate-race-async", headers=admin_hdr)
    assert locked_async.status_code == 409


async def test_audit3_security_integrity_state_wdc_pu_pitcrew_and_championship_guards(
    client: AsyncClient,
) -> None:
    import json

    from f1ms_api.db.orm_models import GrandPrixRecord, ScoutPoolEntry
    from f1ms_api.db.session import get_session_factory
    from sqlalchemy import select

    # 1. Auth input validation rejects whitespace-only username/password and malformed email
    assert (
        await client.post(
            "/api/auth/setup-admin",
            json={"username": "   ", "email": "boss@f1ms.local", "password": "SuperPassword123"},
        )
    ).status_code == 422
    assert (
        await client.post(
            "/api/auth/setup-admin",
            json={"username": "boss", "email": "not-an-email", "password": "SuperPassword123"},
        )
    ).status_code == 422
    assert (
        await client.post(
            "/api/auth/setup-admin",
            json={"username": "boss", "email": "boss@f1ms.local", "password": "        "},
        )
    ).status_code == 422

    admin_hdr, champ_id, calendar, _ = await _bootstrap_admin_and_champ(client)
    gp1_id, gp2_id, gp3_id = calendar[0]["id"], calendar[1]["id"], calendar[2]["id"]
    teams_admin = (await client.get(f"/api/teams?championship_id={champ_id}", headers=admin_hdr)).json()
    mcl = next(t for t in teams_admin if t["code"] == "MCL")
    fer = next(t for t in teams_admin if t["code"] == "FER")

    # 2. Team private intelligence redaction & export-txt RBAC
    anon_fer = (await client.get(f"/api/teams/{fer['id']}")).json()
    assert anon_fer["private_redacted"] is True
    assert anon_fer["budget_usd"] is None
    assert anon_fer["cost_cap_spent_usd"] is None
    assert anon_fer["sponsors"] == []
    assert anon_fer["engineering"]["atr_hours_remaining"] is None
    assert (await client.get(f"/api/teams/{fer['id']}/export-txt")).status_code == 401

    assert (
        await client.post(
            "/api/auth/users",
            headers=admin_hdr,
            json={
                "username": "mcl_tp",
                "email": "mcl_tp@f1ms.local",
                "password": "ManagerPassword123",
                "role": "MANAGER",
                "team_id": mcl["id"],
            },
        )
    ).status_code == 201
    mcl_login = (
        await client.post("/api/auth/login", json={"username": "mcl_tp", "password": "ManagerPassword123"})
    ).json()
    mcl_hdr = {"Authorization": f"Bearer {mcl_login['access_token']}"}
    mcl_refresh = mcl_login["refresh_token"]

    # Rival manager sees FER redacted and cannot export FER .txt, but sees own MCL full data
    rival_fer = (await client.get(f"/api/teams/{fer['id']}", headers=mcl_hdr)).json()
    assert rival_fer["private_redacted"] is True and rival_fer["budget_usd"] is None
    assert (await client.get(f"/api/teams/{fer['id']}/export-txt", headers=mcl_hdr)).status_code == 403
    own_mcl = (await client.get(f"/api/teams/{mcl['id']}", headers=mcl_hdr)).json()
    assert own_mcl["private_redacted"] is False and own_mcl["budget_usd"] > 0
    assert (await client.get(f"/api/teams/{mcl['id']}/export-txt", headers=mcl_hdr)).status_code == 200

    # 3. Refresh token single-use rotation & logout revocation
    ref1 = await client.post("/api/auth/refresh", json={"refresh_token": mcl_refresh})
    assert ref1.status_code == 200
    rotated_refresh = ref1.json()["refresh_token"]
    # Reusing the old refresh token MUST fail with 401
    assert (await client.post("/api/auth/refresh", json={"refresh_token": mcl_refresh})).status_code == 401
    # Logout revokes the rotated refresh token
    assert (await client.post("/api/auth/logout", json={"refresh_token": rotated_refresh})).status_code == 200
    assert (await client.post("/api/auth/refresh", json={"refresh_token": rotated_refresh})).status_code == 401

    # 4. Pit Crew training capped at 1 session per between-GP interval
    assert (
        await client.post(f"/api/teams/{mcl['id']}/pit-crew/train", headers=mcl_hdr, json={"focus": "SPEED"})
    ).status_code == 200
    assert (
        await client.post(f"/api/teams/{mcl['id']}/pit-crew/train", headers=mcl_hdr, json={"focus": "RECOVERY"})
    ).status_code == 409

    # 5. Simulate GP1, then verify deep result_json tamper detection + WDC retention after replacing winner
    r1 = await client.post(f"/api/grand-prix/{gp1_id}/simulate-race", headers=admin_hdr)
    assert r1.status_code == 200
    winner_code = r1.json()["winner"]["driver_code"]
    winner_team_code = r1.json()["winner"]["team_code"]
    winner_team = next(t for t in teams_admin if t["code"] == winner_team_code)

    # Tamper directly with gp1.result_json in DB -> verify-integrity MUST detect it!
    async with get_session_factory()() as db:
        gp1_rec = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp1_id))).scalar_one()
        orig_result_json = gp1_rec.result_json
        tampered = json.loads(orig_result_json or "[]")
        tampered[0]["points"] = 999
        gp1_rec.result_json = json.dumps(tampered)
        await db.commit()

    bad_audit = (await client.get(f"/api/grand-prix/{gp1_id}/verify-integrity")).json()
    assert bad_audit["verified"] is False
    assert bad_audit["result_hash_ok"] is False

    # Restore original result_json -> verified returns True
    async with get_session_factory()() as db:
        gp1_rec = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp1_id))).scalar_one()
        gp1_rec.result_json = orig_result_json
        await db.commit()
    ok_audit = (await client.get(f"/api/grand-prix/{gp1_id}/verify-integrity")).json()
    assert ok_audit["verified"] is True and ok_audit["result_hash_ok"] is True and ok_audit["chain_ok"] is True

    # Replace the GP1 winner's seat mid-season via Scouting -> winner MUST remain in WDC with points & win!
    winner_seat = next(d["seat"] for d in winner_team["drivers"] if d["code"] == winner_code)
    async with get_session_factory()() as db:
        cand = ScoutPoolEntry(
            championship_id=champ_id,
            candidate_code="cand-wdc-test",
            category="DRIVER",
            name="Alex Replacement",
            nationality="ESP",
            age=21,
            series="F2",
            estimated_overall=79,
            true_overall=80,
            potential=90,
            salary_demand_usd=900_000,
            attributes_json="{}",
            scouted_by_json="[]",
        )
        db.add(cand)
        await db.commit()
        await db.refresh(cand)
        rep_cand_id = cand.id

    hire_res = await client.post(
        f"/api/teams/{winner_team['id']}/scouting/hire/{rep_cand_id}",
        headers=admin_hdr,
        json={"target_seat": winner_seat},
    )
    assert hire_res.status_code == 200
    ov_after_hire = (await client.get(f"/api/championships/{champ_id}/overview")).json()
    wdc_winner_row = next((d for d in ov_after_hire["wdc"] if d["driver_code"] == winner_code), None)
    assert wdc_winner_row is not None
    assert wdc_winner_row["points"] >= 25 and wdc_winner_row["wins"] == 1

    # After GP1 finishes, Pit Crew training unlocks for the new between-GP interval, and PU install is per-car!
    assert (
        await client.post(f"/api/teams/{mcl['id']}/pit-crew/train", headers=mcl_hdr, json={"focus": "RECOVERY"})
    ).status_code == 200
    mcl_before_pu = (await client.get(f"/api/teams/{mcl['id']}", headers=mcl_hdr)).json()
    c1_ice_before = mcl_before_pu["power_unit"]["car_wear"]["1"]["ice"]
    assert c1_ice_before > 0.0
    pu_res = await client.post(
        f"/api/teams/{mcl['id']}/pu/install",
        headers=mcl_hdr,
        json={"seat": 2, "component": "ice"},
    )
    assert pu_res.status_code == 200
    pu_state = pu_res.json()["team"]["power_unit"]
    assert pu_state["car_wear"]["2"]["ice"] == 0.0
    assert pu_state["car_wear"]["1"]["ice"] == c1_ice_before

    # 6. GP2 Qualifying single-shot lock + Parc Ferme blocks PU install
    assert (await client.post(f"/api/grand-prix/{gp2_id}/simulate-qualifying", headers=admin_hdr)).status_code == 200
    assert (await client.post(f"/api/grand-prix/{gp2_id}/simulate-qualifying", headers=admin_hdr)).status_code == 409
    assert (
        await client.post(f"/api/teams/{mcl['id']}/pu/install", headers=mcl_hdr, json={"seat": 1, "component": "turbo"})
    ).status_code == 409

    # 7. SIMULATING status blocks Practice, Qualifying, and Season Rollover
    async with get_session_factory()() as db:
        gp3_rec = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp3_id))).scalar_one()
        gp3_rec.status = "SIMULATING"
        await db.commit()
    assert (await client.post(f"/api/grand-prix/{gp3_id}/simulate-practice", headers=admin_hdr)).status_code == 409
    assert (await client.post(f"/api/grand-prix/{gp3_id}/simulate-qualifying", headers=admin_hdr)).status_code == 409
    assert (
        await client.post(
            f"/api/championships/{champ_id}/rollover",
            headers=admin_hdr,
            json={"regulation_change_severity": 0.15},
        )
    ).status_code == 409

    # 8. Custom championship validation rejects empty/invalid slugs & differentiates multi-USA oval GP names
    assert (
        await client.post(
            "/api/championships",
            headers=admin_hdr,
            json={"name": "Empty Champ", "season_year": 2026, "circuit_slugs": []},
        )
    ).status_code == 422
    assert (
        await client.post(
            "/api/championships",
            headers=admin_hdr,
            json={"name": "Bad Slug Champ", "season_year": 2026, "circuit_slugs": ["not-a-real-circuit"]},
        )
    ).status_code == 422
    oval_champ = await client.post(
        "/api/championships",
        headers=admin_hdr,
        json={
            "name": "Copa Óvalos Norteamérica",
            "season_year": 2026,
            "circuit_slugs": ["indianapolis-oval", "daytona-oval", "sanair"],
            "sprint_slugs": [],
        },
    )
    assert oval_champ.status_code == 201
    oval_ov = (await client.get(f"/api/championships/{oval_champ.json()['id']}/overview")).json()
    gp_names = [g["gp_name"] for g in oval_ov["calendar"]]
    assert len(set(gp_names)) == 3  # Indianapolis Oval & Daytona Oval do NOT duplicate "Gran Premio de USA"

    # 9. Login rate limiter returns HTTP 429 after 10 failed attempts
    for _ in range(10):
        bad_login = await client.post("/api/auth/login", json={"username": "mcl_tp", "password": "WrongPassword!"})
        assert bad_login.status_code == 401
    throttled = await client.post("/api/auth/login", json={"username": "mcl_tp", "password": "WrongPassword!"})
    assert throttled.status_code == 429
    assert "retry-after" in {k.lower() for k in throttled.headers}


async def test_commentary_density_api_landmarks_and_qualifying_telemetry(client: AsyncClient) -> None:
    admin_hdr, _, calendar, _ = await _bootstrap_admin_and_champ(client)
    gp_id = calendar[0]["id"]

    # All 64 circuits expose 3 real sector landmarks over REST API
    circs = (await client.get("/api/circuits")).json()
    assert len(circs) == 64
    assert all(len(c.get("sector_landmarks") or []) == 3 for c in circs)

    # Qualifying returns hybrid telemetry commentary with purple sectors
    q_res = await client.post(f"/api/grand-prix/{gp_id}/simulate-qualifying", headers=admin_hdr)
    assert q_res.status_code == 200
    q_comm = q_res.json()["qualifying"]["commentary"]
    assert len(q_comm) >= 4
    assert any("PÚRPURA" in line for line in q_comm)

    # Race accepts selectable commentary_density="EXHAUSTIVE" and embeds it in the .txt report
    r_res = await client.post(
        f"/api/grand-prix/{gp_id}/simulate-race",
        headers=admin_hdr,
        json={"commentary_density": "EXHAUSTIVE"},
    )
    assert r_res.status_code == 200
    assert r_res.json()["commentary_density"] == "EXHAUSTIVE"
    txt = (await client.get(f"/api/grand-prix/{gp_id}/export-report-txt")).text
    assert "Crónica: EXHAUSTIVA" in txt
    assert "CRÓNICA Y TELEMETRÍA DE CLASIFICACIÓN" in txt
    assert "DIRECTO VUELTA A VUELTA — NARRACIÓN EN VIVO (EXHAUSTIVA)" in txt


async def test_waves_1_to_3_perf_pragmas_rd_delivery_and_redis_auth(client: AsyncClient) -> None:
    from f1ms_api.auth.security import reset_revoked_jtis, set_auth_redis_for_tests
    from f1ms_api.db.session import get_engine
    from sqlalchemy import text

    # 1. Wave 1: Healthcheck probes DB & adds X-Process-Time header
    health = await client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["db"] == "ok"
    assert "x-process-time" in {k.lower() for k in health.headers}

    # 2. Wave 1: /api/circuits sends Cache-Control & supports GZip compression
    circs_resp = await client.get("/api/circuits", headers={"Accept-Encoding": "gzip"})
    assert circs_resp.status_code == 200
    assert "max-age=3600" in circs_resp.headers.get("cache-control", "")
    assert circs_resp.headers.get("content-encoding") == "gzip"

    # 3. Wave 1: SQLite connection PRAGMAs enable foreign_keys=ON and WAL journal mode
    async with get_engine().connect() as conn:
        fk = (await conn.execute(text("PRAGMA foreign_keys"))).scalar_one()
        jm = (await conn.execute(text("PRAGMA journal_mode"))).scalar_one()
    assert int(fk) == 1
    assert str(jm).lower() == "wal"

    admin_hdr, champ_id, calendar, _ = await _bootstrap_admin_and_champ(client)
    gp1_id = calendar[0]["id"]
    teams_admin = (await client.get(f"/api/teams?championship_id={champ_id}", headers=admin_hdr)).json()
    fer = next(t for t in teams_admin if t["code"] == "FER")
    floor_before = fer["car"]["floor"]

    # 4. Wave 3: R&D MANUFACTURE queues PendingUpgrade (1 GP), redacted for anon, auto-delivered after GP1
    dev = await client.post(
        f"/api/teams/{fer['id']}/develop",
        headers=admin_hdr,
        json={"target_category": "CAR", "part_name": "floor", "kind": "MANUFACTURE", "engineers_assigned": 8},
    )
    assert dev.status_code == 200
    assert dev.json()["outcome"]["pending_delivery"] is True

    fer_admin = (await client.get(f"/api/teams/{fer['id']}", headers=admin_hdr)).json()
    assert len(fer_admin["pending_upgrades"]) == 1
    assert fer_admin["car"]["floor"] == floor_before
    fer_anon = (await client.get(f"/api/teams/{fer['id']}")).json()
    assert fer_anon["pending_upgrades"] == []

    # Simulate GP1 -> delivers the 1-GP pending upgrade automatically
    sim = await client.post(f"/api/grand-prix/{gp1_id}/simulate-race", headers=admin_hdr)
    assert sim.status_code == 200
    fer_after = (await client.get(f"/api/teams/{fer['id']}", headers=admin_hdr)).json()
    assert fer_after["pending_upgrades"] == []
    assert fer_after["car"]["floor"] > floor_before

    # 5. Wave 1 & 2: ?include_snapshots=false omits lap_snapshots & exposes circuit sector_landmarks
    gp_lite = (await client.get(f"/api/grand-prix/{gp1_id}?include_snapshots=false")).json()
    assert gp_lite["lap_snapshots"] == []
    assert len(gp_lite["circuit"]["sector_landmarks"]) == 3
    gp_full = (await client.get(f"/api/grand-prix/{gp1_id}?include_snapshots=true")).json()
    assert len(gp_full["lap_snapshots"]) > 0

    # 6. Wave 3: Optional Redis-backed JTI revocation & login rate-limiting (cross-worker consistency)
    class _FakeAsyncRedis:
        def __init__(self) -> None:
            self.kv: dict[str, str] = {}

        async def setex(self, key: str, _ttl: int, value: str) -> None:
            self.kv[key] = str(value)

        async def exists(self, key: str) -> int:
            return 1 if key in self.kv else 0

        async def mget(self, *keys: str) -> list[str | None]:
            return [self.kv.get(k) for k in keys]

        async def incr(self, key: str) -> int:
            nxt = int(self.kv.get(key, "0")) + 1
            self.kv[key] = str(nxt)
            return nxt

        async def expire(self, _key: str, _ttl: int) -> None:
            return None

        async def delete(self, key: str) -> None:
            self.kv.pop(key, None)

    fake_redis = _FakeAsyncRedis()
    set_auth_redis_for_tests(fake_redis)
    try:
        login_res = await client.post(
            "/api/auth/login", json={"username": "boss", "password": "SuperPassword123"}
        )
        assert login_res.status_code == 200
        rt = login_res.json()["refresh_token"]

        # Logout revokes JTI in Redis; clear local in-memory cache to simulate a second API worker
        assert (await client.post("/api/auth/logout", json={"refresh_token": rt})).status_code == 200
        reset_revoked_jtis()
        assert (await client.post("/api/auth/refresh", json={"refresh_token": rt})).status_code == 401

        # Distributed login rate-limit via Redis triggers HTTP 429 on 11th failed attempt
        for _ in range(10):
            r_bad = await client.post(
                "/api/auth/login", json={"username": "redis_victim", "password": "WrongPassword!"}
            )
            assert r_bad.status_code == 401
        r_429 = await client.post(
            "/api/auth/login", json={"username": "redis_victim", "password": "WrongPassword!"}
        )
        assert r_429.status_code == 429
    finally:
        set_auth_redis_for_tests(None)

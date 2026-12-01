"""End-to-end integration tests for F1MS Modern FastAPI backend."""

from __future__ import annotations

from pathlib import Path

import pytest
from f1ms_api.config import get_settings
from f1ms_api.db.session import init_db, reset_engine
from f1ms_api.main import create_app
from httpx import ASGITransport, AsyncClient


@pytest.fixture
async def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_f1ms.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    reset_engine()
    await init_db()
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    reset_engine()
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

    # 2. Circuits catalog (24+ tracks with SVG)
    circs = await client.get("/api/circuits")
    assert circs.status_code == 200 and len(circs.json()) >= 24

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

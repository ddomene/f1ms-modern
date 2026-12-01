"""Grand Prix orchestration service: Practice -> Qualy -> Race + WDC/WCC + Anti-Fraud Seal."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from f1ms_engine.models import (
    Compound,
    ParameterFeedback,
    PracticeDriverReport,
    QualifyingEntry,
    QualifyingResult,
    Team,
    TeamStrategySheet,
    Weather,
)
from f1ms_engine.operations import apply_post_gp_wear_and_recovery, settle_gp_sponsors
from f1ms_engine.qualifying import simulate_qualifying
from f1ms_engine.setup import evaluate_practice_setup
from f1ms_engine.simulator import simulate_grand_prix
from f1ms_engine.validation import generate_default_strategy_sheet
from f1ms_importers.circuits_catalog import CIRCUITS_CATALOG, get_circuit
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from f1ms_api.db.orm_models import Championship, GrandPrixRecord, StrategySubmission, TeamRecord
from f1ms_api.services.team_mapper import (
    apply_team_to_record,
    championship_rules_from_record,
    compute_gp_security_seal,
    record_to_team,
    sha256_short,
    strategy_from_dict,
    strategy_to_dict,
)


async def _load_gp_context(
    db: AsyncSession, gp_id: str
) -> tuple[GrandPrixRecord, Championship, list[TeamRecord], list[Team], dict[str, TeamStrategySheet]]:
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gran Premio no encontrado.")
    champ = (await db.execute(select(Championship).where(Championship.id == gp.championship_id))).scalar_one()
    team_recs = list(
        (await db.execute(select(TeamRecord).where(TeamRecord.championship_id == champ.id).order_by(TeamRecord.code))).scalars().all()
    )
    if not team_recs:
        raise HTTPException(status_code=400, detail="El campeonato no tiene escuderías registradas.")

    rules = championship_rules_from_record(champ)
    circuit = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    subs = list(
        (await db.execute(select(StrategySubmission).where(StrategySubmission.grand_prix_id == gp.id))).scalars().all()
    )
    sub_by_team = {s.team_id: s for s in subs}

    teams: list[Team] = []
    strategies: dict[str, TeamStrategySheet] = {}
    for rec in team_recs:
        team = record_to_team(rec)
        teams.append(team)
        sub = sub_by_team.get(rec.id)
        if sub:
            sheet = strategy_from_dict(json.loads(sub.strategy_json or "{}"), fallback_code=team.code)
        else:
            sheet = generate_default_strategy_sheet(team, circuit, rules)
        # Merge pending PU grid penalties stored on team record
        pending_pens = json.loads(rec.pending_grid_penalties_json or "{}")
        for seat_str, pen_val in pending_pens.items():
            seat_i = int(seat_str)
            sheet.grid_penalties[seat_i] = sheet.grid_penalties.get(seat_i, 0) + int(pen_val)
        strategies[team.code] = sheet

    return gp, champ, team_recs, teams, strategies


async def simulate_gp_practice(db: AsyncSession, gp_id: str) -> list[dict[str, Any]]:
    gp, champ, _, teams, strategies = await _load_gp_context(db, gp_id)
    if gp.status == "FINISHED":
        raise HTTPException(status_code=409, detail="El Gran Premio ya ha finalizado.")
    circuit = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    rules = championship_rules_from_record(champ)

    reports: list[PracticeDriverReport] = []
    for team in teams:
        sheet = strategies[team.code]
        for drv in team.race_drivers():
            plan = sheet.car_plans.get(drv.seat) or generate_default_strategy_sheet(team, circuit, rules).car_plans[drv.seat]
            eng = team.engineer_for_seat(drv.seat)
            reports.append(evaluate_practice_setup(team, drv, eng, circuit, plan.setup, gp.seed))

    payload = [asdict(r) for r in reports]
    gp.practice_json = json.dumps(payload, ensure_ascii=False)
    if gp.status == "SCHEDULED":
        gp.status = "PRACTICE_DONE"
    await db.commit()
    return payload


async def simulate_gp_qualifying(db: AsyncSession, gp_id: str) -> dict[str, Any]:
    gp, champ, _, teams, strategies = await _load_gp_context(db, gp_id)
    if gp.status == "FINISHED":
        raise HTTPException(status_code=409, detail="El Gran Premio ya ha finalizado.")
    circuit = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    rules = championship_rules_from_record(champ)

    if not gp.practice_json:
        await simulate_gp_practice(db, gp_id)
        await db.refresh(gp)

    practice_raw = json.loads(gp.practice_json or "[]")
    confidences = {r["driver_code"]: float(r["setup_confidence"]) for r in practice_raw}
    qualy = simulate_qualifying(teams, circuit, rules, confidences, strategies, gp.seed)
    payload = {
        "session_name": qualy.session_name,
        "weather": qualy.weather.value,
        "entries": [{**asdict(e), "compound": e.compound.value} for e in qualy.entries],
    }
    gp.qualifying_json = json.dumps(payload, ensure_ascii=False)
    gp.status = "QUALY_DONE"
    await db.commit()
    return payload


async def simulate_gp_race(db: AsyncSession, gp_id: str) -> GrandPrixRecord:
    gp, champ, team_recs, teams, strategies = await _load_gp_context(db, gp_id)
    if gp.status == "FINISHED":
        gp.blocked_resim_attempts += 1
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Bloqueo antifraude: este Gran Premio ya fue simulado y sellado con HMAC-SHA256. "
                f"Intentos bloqueados registrados: {gp.blocked_resim_attempts}."
            ),
        )

    circuit = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    rules = championship_rules_from_record(champ)

    # Rebuild existing practice / qualifying if already simulated step-by-step
    practice_objs: list[PracticeDriverReport] | None = None
    if gp.practice_json:
        practice_objs = []
        for item in json.loads(gp.practice_json):
            params = [ParameterFeedback(**p) for p in item["parameters"]]
            practice_objs.append(PracticeDriverReport(**{**item, "parameters": params}))

    qualy_obj: QualifyingResult | None = None
    if gp.qualifying_json:
        qraw = json.loads(gp.qualifying_json)
        qualy_obj = QualifyingResult(
            session_name=qraw["session_name"],
            weather=Weather(qraw["weather"]),
            entries=[
                QualifyingEntry(**{**e, "compound": Compound(e["compound"])})
                for e in qraw["entries"]
            ],
        )

    # Previous chain hash from last finished GP in this championship
    prev_gp = (
        await db.execute(
            select(GrandPrixRecord)
            .where(GrandPrixRecord.championship_id == champ.id, GrandPrixRecord.status == "FINISHED")
            .order_by(GrandPrixRecord.round_number.desc())
        )
    ).scalars().first()
    prev_chain_hash = prev_gp.security_seal if (prev_gp and prev_gp.security_seal) else "GENESIS-0000-0000-0000"

    pre_gp_hash = sha256_short(
        {
            "circuit": circuit.slug,
            "seed": gp.seed,
            "strategies": {k: strategy_to_dict(v) for k, v in sorted(strategies.items())},
            "cars": {t.code: asdict(t.car) for t in teams},
        }
    )

    result = simulate_grand_prix(
        teams=teams,
        circuit=circuit,
        rules=rules,
        strategies=strategies,
        seed=gp.seed,
        is_sprint_weekend=gp.is_sprint,
        practice_reports=practice_objs,
        qualifying_result=qualy_obj,
    )

    classification_dicts = [asdict(r) for r in result.race_classification]
    result_hash = sha256_short(
        {
            "classification": [
                {"pos": r["position"], "drv": r["driver_code"], "time": r["total_time_s"], "pts": r["points"]}
                for r in classification_dicts
            ],
            "fl": result.fastest_lap_driver,
        }
    )
    seal_code = compute_gp_security_seal(gp.id, gp.seed, prev_chain_hash, pre_gp_hash, result_hash)

    # Re-render txt report with finalized HMAC-SHA256 seal embedded
    from f1ms_engine.narrator import render_classic_txt_report

    txt_with_seal = render_classic_txt_report(
        circuit=circuit,
        seed=gp.seed,
        weather_summary=result.weather_summary,
        qualifying=result.qualifying,
        classification=result.race_classification,
        pit_stops=result.pit_stops,
        events=result.events,
        chronicle=result.editorial_chronicle,
        fastest_lap_driver=result.fastest_lap_driver,
        fastest_lap_time=result.fastest_lap_time_s,
        driver_of_the_day=result.driver_of_the_day,
        seal_metadata={
            "seal_code": seal_code,
            "prev_chain_hash": prev_chain_hash,
            "pre_gp_hash": pre_gp_hash,
            "result_hash": result_hash,
            "status": "CERTIFICADO VERIFICADO - SIMULACION UNICA",
        },
    )

    gp.practice_json = json.dumps([asdict(r) for r in result.practice], ensure_ascii=False)
    gp.qualifying_json = json.dumps(
        {
            "session_name": result.qualifying.session_name,
            "weather": result.qualifying.weather.value,
            "entries": [{**asdict(e), "compound": e.compound.value} for e in result.qualifying.entries],
        },
        ensure_ascii=False,
    )
    gp.sprint_json = (
        json.dumps([asdict(r) for r in result.sprint], ensure_ascii=False) if result.sprint else None
    )
    gp.result_json = json.dumps(classification_dicts, ensure_ascii=False)
    gp.snapshots_json = json.dumps([asdict(s) for s in result.lap_snapshots], ensure_ascii=False)
    gp.events_json = json.dumps([asdict(e) for e in result.events], ensure_ascii=False)
    gp.pit_stops_json = json.dumps(
        [{**asdict(p), "from_compound": p.from_compound.value, "to_compound": p.to_compound.value} for p in result.pit_stops],
        ensure_ascii=False,
    )
    gp.chronicle_json = json.dumps(result.editorial_chronicle, ensure_ascii=False)
    gp.txt_report = txt_with_seal
    gp.weather_summary = result.weather_summary
    gp.fastest_lap_driver = result.fastest_lap_driver
    gp.fastest_lap_time_s = f"{result.fastest_lap_time_s:.3f}" if result.fastest_lap_time_s else None
    gp.driver_of_the_day = result.driver_of_the_day
    gp.security_seal = seal_code
    gp.prev_chain_hash = prev_chain_hash
    gp.pre_gp_hash = pre_gp_hash
    gp.result_hash = result_hash
    gp.status = "FINISHED"

    # Apply post-GP PU wear, engineer affinity growth, sponsor payouts, and clear served grid penalties
    rec_by_code = {r.code: r for r in team_recs}
    for team in teams:
        apply_post_gp_wear_and_recovery(team)
        settle_gp_sponsors(team, result.qualifying, result.race_classification)
        rec = rec_by_code[team.code]
        rec.pending_grid_penalties_json = "{}"
        apply_team_to_record(team, rec)

    await db.commit()
    await db.refresh(gp)
    return gp


def compute_wdc_wcc_standings(
    team_recs: list[TeamRecord], gps: list[GrandPrixRecord]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Aggregate World Drivers' Championship (WDC) and Constructors' Championship (WCC)."""
    driver_pts: dict[str, dict[str, Any]] = {}
    team_pts: dict[str, dict[str, Any]] = {}

    for rec in team_recs:
        team = record_to_team(rec)
        team_pts[team.code] = {
            "team_id": rec.id,
            "team_code": team.code,
            "team_name": team.name,
            "primary_color": team.primary_color,
            "supplier": team.power_unit.supplier_name,
            "is_works": team.power_unit.is_works_manufacturer,
            "car_overall": team.car.overall,
            "pu_power": team.power_unit.effective_power,
            "points": 0,
            "wins": 0,
            "podiums": 0,
            "poles": 0,
        }
        for drv in team.race_drivers():
            driver_pts[drv.code] = {
                "driver_code": drv.code,
                "driver_name": drv.name,
                "number": drv.number,
                "nationality": drv.nationality,
                "team_code": team.code,
                "team_name": team.name,
                "team_color": team.primary_color,
                "points": 0,
                "wins": 0,
                "podiums": 0,
                "poles": 0,
                "fastest_laps": 0,
                "dnfs": 0,
            }

    for gp in gps:
        if gp.status != "FINISHED":
            continue
        if gp.qualifying_json:
            qdata = json.loads(gp.qualifying_json)
            if qdata.get("entries"):
                pole = qdata["entries"][0]
                if pole["driver_code"] in driver_pts:
                    driver_pts[pole["driver_code"]]["poles"] += 1
                if pole["team_code"] in team_pts:
                    team_pts[pole["team_code"]]["poles"] += 1

        if gp.sprint_json:
            for sr in json.loads(gp.sprint_json):
                if sr["driver_code"] in driver_pts:
                    driver_pts[sr["driver_code"]]["points"] += int(sr.get("points", 0))
                if sr["team_code"] in team_pts:
                    team_pts[sr["team_code"]]["points"] += int(sr.get("points", 0))

        for rr in json.loads(gp.result_json or "[]"):
            dc = rr["driver_code"]
            tc = rr["team_code"]
            pts = int(rr.get("points", 0))
            pos = int(rr.get("position", 99))
            if dc in driver_pts:
                driver_pts[dc]["points"] += pts
                if rr.get("status") == "FINISHED":
                    if pos == 1:
                        driver_pts[dc]["wins"] += 1
                    if pos <= 3:
                        driver_pts[dc]["podiums"] += 1
                    if rr.get("fastest_lap"):
                        driver_pts[dc]["fastest_laps"] += 1
                else:
                    driver_pts[dc]["dnfs"] += 1
            if tc in team_pts:
                team_pts[tc]["points"] += pts
                if rr.get("status") == "FINISHED":
                    if pos == 1:
                        team_pts[tc]["wins"] += 1
                    if pos <= 3:
                        team_pts[tc]["podiums"] += 1

    wdc = sorted(driver_pts.values(), key=lambda x: (-x["points"], -x["wins"], -x["podiums"], x["driver_code"]))
    for i, row in enumerate(wdc, start=1):
        row["position"] = i

    wcc = sorted(team_pts.values(), key=lambda x: (-x["points"], -x["wins"], -x["podiums"], x["team_code"]))
    for i, row in enumerate(wcc, start=1):
        row["position"] = i

    return wdc, wcc

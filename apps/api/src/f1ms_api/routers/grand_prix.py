"""Grand Prix strategy (*str.txt with pre-session secrecy), step/full simulation, and HMAC-SHA256 audit."""

from __future__ import annotations

import hmac
import json
from typing import Any

from f1ms_engine.models import CommentaryDensity
from f1ms_engine.validation import (
    autofix_strategy_sheet,
    generate_default_strategy_sheet,
    validate_strategy_sheet,
)
from f1ms_importers import CIRCUITS_CATALOG, export_strategy_txt, get_circuit, parse_strategy_txt
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import defer

from f1ms_api.auth.security import get_optional_user, require_admin, require_manager_or_admin
from f1ms_api.db.orm_models import (
    Championship,
    GrandPrixRecord,
    StrategySubmission,
    TeamRecord,
    User,
)
from f1ms_api.db.session import get_db
from f1ms_api.services.gp_service import (
    simulate_gp_practice,
    simulate_gp_qualifying,
    simulate_gp_race,
)
from f1ms_api.services.queue_service import enqueue_gp_simulation, get_gp_job_status
from f1ms_api.services.team_mapper import (
    championship_rules_from_record,
    compute_gp_security_seal,
    record_to_team,
    sha256_short,
    strategy_from_dict,
    strategy_to_dict,
)

router = APIRouter(prefix="/api/grand-prix", tags=["Grand Prix & Race Center"])

_DEFER_ALL_BLOBS = (
    defer(GrandPrixRecord.practice_json),
    defer(GrandPrixRecord.qualifying_json),
    defer(GrandPrixRecord.sprint_json),
    defer(GrandPrixRecord.result_json),
    defer(GrandPrixRecord.snapshots_json),
    defer(GrandPrixRecord.events_json),
    defer(GrandPrixRecord.pit_stops_json),
    defer(GrandPrixRecord.chronicle_json),
    defer(GrandPrixRecord.txt_report),
)

_DEFER_EXCEPT_TXT = (
    defer(GrandPrixRecord.practice_json),
    defer(GrandPrixRecord.qualifying_json),
    defer(GrandPrixRecord.sprint_json),
    defer(GrandPrixRecord.result_json),
    defer(GrandPrixRecord.snapshots_json),
    defer(GrandPrixRecord.events_json),
    defer(GrandPrixRecord.pit_stops_json),
    defer(GrandPrixRecord.chronicle_json),
)

_DEFER_EXCEPT_RESULT = (
    defer(GrandPrixRecord.practice_json),
    defer(GrandPrixRecord.qualifying_json),
    defer(GrandPrixRecord.sprint_json),
    defer(GrandPrixRecord.snapshots_json),
    defer(GrandPrixRecord.events_json),
    defer(GrandPrixRecord.pit_stops_json),
    defer(GrandPrixRecord.chronicle_json),
    defer(GrandPrixRecord.txt_report),
)


class SubmitStrategyRequest(BaseModel):
    strategy: dict[str, Any] | None = None
    raw_text: str | None = None


class VerifyTxtRequest(BaseModel):
    txt_report: str


class SimulateRaceRequest(BaseModel):
    commentary_density: CommentaryDensity = CommentaryDensity.BALANCED


@router.get("/{gp_id}")
async def get_grand_prix(
    gp_id: str,
    include_snapshots: bool = Query(default=True),
    user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    stmt = select(GrandPrixRecord).options(defer(GrandPrixRecord.txt_report)).where(GrandPrixRecord.id == gp_id)
    if not include_snapshots:
        stmt = stmt.options(defer(GrandPrixRecord.snapshots_json))
    gp = (await db.execute(stmt)).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=404, detail="Gran Premio no encontrado.")
    circ = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]

    # Pre-session secrecy: do not leak rival setup values & feedback in practice_json before GP finishes
    practice_data = json.loads(gp.practice_json) if gp.practice_json else []
    if gp.status != "FINISHED" and practice_data:
        if user is not None and user.role == "ADMIN":
            pass
        elif user is not None and user.role == "MANAGER":
            owned_teams = list(
                (
                    await db.execute(
                        select(TeamRecord).where(
                            TeamRecord.championship_id == gp.championship_id,
                            (TeamRecord.id == user.team_id) | (TeamRecord.manager_user_id == user.id),
                        )
                    )
                ).scalars().all()
            )
            allowed_codes = {t.code for t in owned_teams}
            practice_data = [p for p in practice_data if p.get("team_code") in allowed_codes]
        else:
            practice_data = []

    return {
        "id": gp.id,
        "championship_id": gp.championship_id,
        "round_number": gp.round_number,
        "gp_name": gp.gp_name,
        "circuit": {
            "slug": circ.slug,
            "name": circ.name,
            "country": circ.country,
            "laps": circ.laps,
            "lap_length_km": circ.lap_length_km,
            "pit_lane_loss_s": circ.pit_lane_loss_s,
            "drs_zones": circ.drs_zones,
            "svg_points": circ.svg_points,
            "fia_grade": circ.fia_grade,
            "category": circ.category,
            "f1_years": circ.f1_years,
            "sector_landmarks": list(circ.sector_landmarks),
        },
        "is_sprint": gp.is_sprint,
        "status": gp.status,
        "seed": gp.seed,
        "weather_summary": gp.weather_summary,
        "practice": practice_data,
        "qualifying": json.loads(gp.qualifying_json) if gp.qualifying_json else None,
        "sprint": json.loads(gp.sprint_json) if gp.sprint_json else None,
        "race_classification": json.loads(gp.result_json) if gp.result_json else [],
        "events": json.loads(gp.events_json) if gp.events_json else [],
        "pit_stops": json.loads(gp.pit_stops_json) if gp.pit_stops_json else [],
        "chronicle": json.loads(gp.chronicle_json) if gp.chronicle_json else None,
        "lap_snapshots": (json.loads(gp.snapshots_json) if gp.snapshots_json else []) if include_snapshots else [],
        "fastest_lap_driver": gp.fastest_lap_driver,
        "fastest_lap_time_s": gp.fastest_lap_time_s,
        "driver_of_the_day": gp.driver_of_the_day,
        "security_seal": gp.security_seal,
        "prev_chain_hash": gp.prev_chain_hash,
        "pre_gp_hash": gp.pre_gp_hash,
        "result_hash": gp.result_hash,
        "blocked_resim_attempts": gp.blocked_resim_attempts,
    }


@router.get("/{gp_id}/strategy/{team_id}")
async def get_strategy(
    gp_id: str,
    team_id: str,
    user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_ALL_BLOBS).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    team_rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if gp is None or team_rec is None:
        raise HTTPException(status_code=404, detail="GP o escudería no encontrados.")
    if team_rec.championship_id != gp.championship_id:
        raise HTTPException(status_code=400, detail="La escudería no pertenece al campeonato de este Gran Premio.")

    # Pre-session tactical secrecy: rival managers & viewers cannot read un-finished GP strategy
    if gp.status != "FINISHED":
        is_owner = user is not None and (
            user.role == "ADMIN"
            or (user.role == "MANAGER" and (user.team_id == team_rec.id or team_rec.manager_user_id == user.id))
        )
        if not is_owner:
            raise HTTPException(
                status_code=403,
                detail="Secreto pre-sesión: solo el ADMIN o el mánager de esta escudería puede ver su estrategia antes del GP.",
            )

    sub = (
        await db.execute(
            select(StrategySubmission).where(
                StrategySubmission.grand_prix_id == gp.id, StrategySubmission.team_id == team_rec.id
            )
        )
    ).scalar_one_or_none()

    champ = (await db.execute(select(Championship).where(Championship.id == gp.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    circ = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    team = record_to_team(team_rec)

    if sub is None:
        default_sheet = generate_default_strategy_sheet(team, circ, rules)
        return {
            "submitted": False,
            "strategy": strategy_to_dict(default_sheet),
            "raw_text": export_strategy_txt(default_sheet),
        }

    return {
        "submitted": True,
        "strategy": json.loads(sub.strategy_json or "{}"),
        "raw_text": sub.raw_text,
    }


@router.put("/{gp_id}/strategy/{team_id}")
async def submit_strategy(
    gp_id: str,
    team_id: str,
    payload: SubmitStrategyRequest,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_ALL_BLOBS).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    team_rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if gp is None or team_rec is None:
        raise HTTPException(status_code=404, detail="GP o escudería no encontrados.")
    if team_rec.championship_id != gp.championship_id:
        raise HTTPException(status_code=400, detail="La escudería no pertenece al campeonato de este Gran Premio.")
    if gp.status in ("FINISHED", "SIMULATING"):
        raise HTTPException(status_code=409, detail="El Gran Premio ya ha finalizado o está en simulación.")
    if user.role != "ADMIN" and user.team_id != team_rec.id and team_rec.manager_user_id != user.id:
        raise HTTPException(status_code=403, detail="Solo puedes editar la estrategia de tu propia escudería.")

    champ = (await db.execute(select(Championship).where(Championship.id == gp.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    team = record_to_team(team_rec)

    if payload.raw_text is not None:
        parsed = parse_strategy_txt(payload.raw_text)
        if not parsed.valid or parsed.sheet is None:
            raise HTTPException(status_code=400, detail={"errors": parsed.errors})
        sheet = parsed.sheet
        orig_code = sheet.team_code
        sheet.team_code = team.code
        sheet.grid_penalties = {}
        raw_txt = payload.raw_text if orig_code == team.code else export_strategy_txt(sheet)
    elif payload.strategy is not None:
        try:
            sheet = strategy_from_dict(
                payload.strategy, fallback_code=team.code, allow_grid_penalties=False
            )
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(status_code=400, detail=f"Estrategia JSON inválida: {exc}") from exc
        sheet.team_code = team.code
        sheet.grid_penalties = {}
        raw_txt = export_strategy_txt(sheet)
    else:
        raise HTTPException(status_code=400, detail="Envía 'strategy' o 'raw_text'.")

    val = validate_strategy_sheet(team, sheet, rules)
    if val.status == "ERRORS":
        raise HTTPException(status_code=400, detail={"errors": val.errors, "warnings": val.warnings})

    sub = (
        await db.execute(
            select(StrategySubmission).where(
                StrategySubmission.grand_prix_id == gp.id, StrategySubmission.team_id == team_rec.id
            )
        )
    ).scalar_one_or_none()

    # Parc Ferme: preserve qualifying-locked setup while allowing race orders/tyre/fuel adjustments
    if gp.status == "QUALY_DONE" and sub is not None:
        prev_sheet = strategy_from_dict(
            json.loads(sub.strategy_json or "{}"), fallback_code=team.code, allow_grid_penalties=False
        )
        for seat_k, prev_plan in prev_sheet.car_plans.items():
            if seat_k in sheet.car_plans:
                sheet.car_plans[seat_k].setup = prev_plan.setup
        raw_txt = export_strategy_txt(sheet)
    strat_json = json.dumps(strategy_to_dict(sheet), ensure_ascii=False)
    if sub is None:
        sub = StrategySubmission(grand_prix_id=gp.id, team_id=team_rec.id, strategy_json=strat_json, raw_text=raw_txt)
        db.add(sub)
    else:
        sub.strategy_json = strat_json
        sub.raw_text = raw_txt

    await db.commit()
    return {"status": "OK", "warnings": val.warnings, "strategy": strategy_to_dict(sheet), "raw_text": raw_txt}


@router.post("/{gp_id}/strategies/validate")
async def validate_gp_strategies(
    gp_id: str, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> list[dict[str, Any]]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_ALL_BLOBS).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=404, detail="GP no encontrado.")
    champ = (await db.execute(select(Championship).where(Championship.id == gp.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    team_recs = list((await db.execute(select(TeamRecord).where(TeamRecord.championship_id == champ.id).order_by(TeamRecord.code))).scalars().all())
    subs = {
        s.team_id: s
        for s in (await db.execute(select(StrategySubmission).where(StrategySubmission.grand_prix_id == gp.id))).scalars().all()
    }
    out = []
    for rec in team_recs:
        team = record_to_team(rec)
        sub = subs.get(rec.id)
        sheet = strategy_from_dict(json.loads(sub.strategy_json), team.code) if sub else None
        res = validate_strategy_sheet(team, sheet, rules)
        out.append({"team_id": rec.id, "team_code": team.code, "team_name": team.name, "status": res.status, "errors": res.errors, "warnings": res.warnings})
    return out


@router.post("/{gp_id}/strategies/autofix")
async def autofix_gp_strategies(
    gp_id: str, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_ALL_BLOBS).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=404, detail="GP no encontrado.")
    champ = (await db.execute(select(Championship).where(Championship.id == gp.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    circ = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
    team_recs = list((await db.execute(select(TeamRecord).where(TeamRecord.championship_id == champ.id))).scalars().all())
    subs = {
        s.team_id: s
        for s in (await db.execute(select(StrategySubmission).where(StrategySubmission.grand_prix_id == gp.id))).scalars().all()
    }
    fixed_count = 0
    for rec in team_recs:
        team = record_to_team(rec)
        sub = subs.get(rec.id)
        if sub is None:
            sheet = generate_default_strategy_sheet(team, circ, rules)
            db.add(
                StrategySubmission(
                    grand_prix_id=gp.id,
                    team_id=rec.id,
                    strategy_json=json.dumps(strategy_to_dict(sheet), ensure_ascii=False),
                    raw_text=export_strategy_txt(sheet),
                )
            )
            fixed_count += 1
        else:
            sheet = strategy_from_dict(json.loads(sub.strategy_json), team.code)
            if validate_strategy_sheet(team, sheet, rules).status != "OK":
                repaired = autofix_strategy_sheet(team, sheet, circ, rules)
                sub.strategy_json = json.dumps(strategy_to_dict(repaired), ensure_ascii=False)
                sub.raw_text = export_strategy_txt(repaired)
                fixed_count += 1
    await db.commit()
    return {"fixed_or_generated": fixed_count}


@router.post("/{gp_id}/simulate-practice")
async def run_practice(
    gp_id: str, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    reports = await simulate_gp_practice(db, gp_id)
    return {"status": "PRACTICE_DONE", "practice": reports}


@router.post("/{gp_id}/simulate-qualifying")
async def run_qualifying(
    gp_id: str, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    qualy = await simulate_gp_qualifying(db, gp_id)
    return {"status": "QUALY_DONE", "qualifying": qualy}


@router.post("/{gp_id}/simulate-race")
async def run_race(
    gp_id: str,
    payload: SimulateRaceRequest | None = None,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    density = (payload.commentary_density if payload else CommentaryDensity.BALANCED).value
    gp = await simulate_gp_race(db, gp_id, commentary_density=density)
    return {
        "id": gp.id,
        "status": gp.status,
        "commentary_density": density,
        "security_seal": gp.security_seal,
        "winner": json.loads(gp.result_json or "[]")[0] if gp.result_json else None,
    }


@router.post("/{gp_id}/simulate-race-async", status_code=202)
async def run_race_async(
    gp_id: str,
    payload: SimulateRaceRequest | None = None,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_ALL_BLOBS).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=404, detail="Gran Premio no encontrado.")
    if gp.status == "FINISHED":
        gp.blocked_resim_attempts += 1
        await db.commit()
        raise HTTPException(
            status_code=409,
            detail=(
                "Bloqueo antifraude: este Gran Premio ya fue simulado y sellado con HMAC-SHA256. "
                f"Intentos bloqueados registrados: {gp.blocked_resim_attempts}."
            ),
        )
    if gp.status == "SIMULATING":
        raise HTTPException(
            status_code=409,
            detail="Simulación ya en curso para este Gran Premio.",
        )
    density = (payload.commentary_density if payload else CommentaryDensity.BALANCED).value
    try:
        return await enqueue_gp_simulation(gp.id, commentary_density=density)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Worker Redis/ARQ no disponible ({exc}). Usa /simulate-race síncrono o inicia Redis.",
        ) from exc


@router.get("/jobs/{job_id}")
async def get_simulation_job(job_id: str, _: User = Depends(require_admin)) -> dict[str, Any]:
    try:
        return await get_gp_job_status(job_id)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Worker Redis/ARQ no disponible ({exc}).",
        ) from exc


@router.get("/{gp_id}/export-report-txt", response_class=PlainTextResponse)
async def export_gp_report_txt(gp_id: str, db: AsyncSession = Depends(get_db)) -> str:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_EXCEPT_TXT).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None or not gp.txt_report:
        raise HTTPException(status_code=404, detail="Reporte .txt aún no disponible para este GP.")
    return gp.txt_report


@router.get("/{gp_id}/verify-integrity")
async def verify_gp_integrity(gp_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_EXCEPT_RESULT).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None or gp.status != "FINISHED" or not gp.security_seal:
        raise HTTPException(status_code=404, detail="Este GP aún no tiene sello criptográfico.")

    # Recompute result hash directly from persisted result_json so direct DB tampering is detected
    classification_dicts = json.loads(gp.result_json or "[]")
    recomputed_result_hash = sha256_short(
        {
            "classification": [
                {"pos": r["position"], "drv": r["driver_code"], "time": r["total_time_s"], "pts": r["points"]}
                for r in classification_dicts
            ],
            "fl": gp.fastest_lap_driver,
        }
    )
    result_hash_ok = hmac.compare_digest(recomputed_result_hash, gp.result_hash or "")

    # Verify chain linkage against the chronologically preceding finished GP
    prev_gp = (
        await db.execute(
            select(GrandPrixRecord)
            .options(*_DEFER_ALL_BLOBS)
            .where(
                GrandPrixRecord.championship_id == gp.championship_id,
                GrandPrixRecord.status == "FINISHED",
                GrandPrixRecord.round_number < gp.round_number,
            )
            .order_by(GrandPrixRecord.round_number.desc())
        )
    ).scalars().first()
    expected_prev_chain = (
        prev_gp.security_seal if (prev_gp and prev_gp.security_seal) else "GENESIS-0000-0000-0000"
    )
    chain_ok = hmac.compare_digest(expected_prev_chain, gp.prev_chain_hash or "")

    recomputed = compute_gp_security_seal(
        gp.id,
        gp.seed,
        expected_prev_chain,
        gp.pre_gp_hash or "",
        recomputed_result_hash,
    )
    seal_ok = hmac.compare_digest(recomputed, gp.security_seal)
    verified = seal_ok and result_hash_ok and chain_ok
    return {
        "verified": verified,
        "seal_ok": seal_ok,
        "result_hash_ok": result_hash_ok,
        "chain_ok": chain_ok,
        "security_seal": gp.security_seal,
        "recomputed_seal": recomputed,
        "prev_chain_hash": gp.prev_chain_hash,
        "expected_prev_chain_hash": expected_prev_chain,
        "pre_gp_hash": gp.pre_gp_hash,
        "result_hash": gp.result_hash,
        "recomputed_result_hash": recomputed_result_hash,
        "blocked_resim_attempts": gp.blocked_resim_attempts,
    }


@router.post("/{gp_id}/verify-txt")
async def verify_pasted_txt(
    gp_id: str, payload: VerifyTxtRequest, db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    gp = (
        await db.execute(select(GrandPrixRecord).options(*_DEFER_EXCEPT_TXT).where(GrandPrixRecord.id == gp_id))
    ).scalar_one_or_none()
    if gp is None or not gp.txt_report:
        raise HTTPException(status_code=404, detail="Reporte oficial no encontrado.")
    exact_match = hmac.compare_digest(
        payload.txt_report.strip().replace("\r\n", "\n").encode("utf-8"),
        gp.txt_report.strip().replace("\r\n", "\n").encode("utf-8"),
    )
    return {
        "authentic": exact_match,
        "security_seal": gp.security_seal,
        "message": (
            "AUTÉNTICO: el archivo .txt coincide bit a bit con la simulación oficial sellada."
            if exact_match
            else "ALTERADO: el texto pegado difiere del reporte oficial sellado en servidor."
        ),
    }

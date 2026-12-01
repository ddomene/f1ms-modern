"""Grand Prix strategy (*str.txt with pre-session secrecy), step/full simulation, and HMAC-SHA256 audit."""

from __future__ import annotations

import json
from typing import Any

from f1ms_engine.validation import (
    autofix_strategy_sheet,
    generate_default_strategy_sheet,
    validate_strategy_sheet,
)
from f1ms_importers import CIRCUITS_CATALOG, export_strategy_txt, get_circuit, parse_strategy_txt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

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
from f1ms_api.services.team_mapper import (
    championship_rules_from_record,
    compute_gp_security_seal,
    record_to_team,
    strategy_from_dict,
    strategy_to_dict,
)

router = APIRouter(prefix="/api/grand-prix", tags=["Grand Prix & Race Center"])


class SubmitStrategyRequest(BaseModel):
    strategy: dict[str, Any] | None = None
    raw_text: str | None = None


class VerifyTxtRequest(BaseModel):
    txt_report: str


@router.get("/{gp_id}")
async def get_grand_prix(gp_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    if gp is None:
        raise HTTPException(status_code=404, detail="Gran Premio no encontrado.")
    circ = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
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
        },
        "is_sprint": gp.is_sprint,
        "status": gp.status,
        "seed": gp.seed,
        "weather_summary": gp.weather_summary,
        "practice": json.loads(gp.practice_json) if gp.practice_json else [],
        "qualifying": json.loads(gp.qualifying_json) if gp.qualifying_json else None,
        "sprint": json.loads(gp.sprint_json) if gp.sprint_json else None,
        "race_classification": json.loads(gp.result_json) if gp.result_json else [],
        "events": json.loads(gp.events_json) if gp.events_json else [],
        "pit_stops": json.loads(gp.pit_stops_json) if gp.pit_stops_json else [],
        "chronicle": json.loads(gp.chronicle_json) if gp.chronicle_json else None,
        "lap_snapshots": json.loads(gp.snapshots_json) if gp.snapshots_json else [],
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
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    team_rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if gp is None or team_rec is None:
        raise HTTPException(status_code=404, detail="GP o escudería no encontrados.")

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
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    team_rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if gp is None or team_rec is None:
        raise HTTPException(status_code=404, detail="GP o escudería no encontrados.")
    if gp.status == "FINISHED":
        raise HTTPException(status_code=409, detail="El Gran Premio ya ha finalizado.")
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
        sheet.team_code = team.code
        raw_txt = payload.raw_text
    elif payload.strategy is not None:
        sheet = strategy_from_dict(payload.strategy, fallback_code=team.code)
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
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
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
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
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
    gp_id: str, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    gp = await simulate_gp_race(db, gp_id)
    return {
        "id": gp.id,
        "status": gp.status,
        "security_seal": gp.security_seal,
        "winner": json.loads(gp.result_json or "[]")[0] if gp.result_json else None,
    }


@router.get("/{gp_id}/export-report-txt", response_class=PlainTextResponse)
async def export_gp_report_txt(gp_id: str, db: AsyncSession = Depends(get_db)) -> str:
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    if gp is None or not gp.txt_report:
        raise HTTPException(status_code=404, detail="Reporte .txt aún no disponible para este GP.")
    return gp.txt_report


@router.get("/{gp_id}/verify-integrity")
async def verify_gp_integrity(gp_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    if gp is None or gp.status != "FINISHED" or not gp.security_seal:
        raise HTTPException(status_code=404, detail="Este GP aún no tiene sello criptográfico.")
    recomputed = compute_gp_security_seal(
        gp.id,
        gp.seed,
        gp.prev_chain_hash or "GENESIS-0000-0000-0000",
        gp.pre_gp_hash or "",
        gp.result_hash or "",
    )
    verified = recomputed == gp.security_seal
    return {
        "verified": verified,
        "security_seal": gp.security_seal,
        "recomputed_seal": recomputed,
        "prev_chain_hash": gp.prev_chain_hash,
        "pre_gp_hash": gp.pre_gp_hash,
        "result_hash": gp.result_hash,
        "blocked_resim_attempts": gp.blocked_resim_attempts,
    }


@router.post("/{gp_id}/verify-txt")
async def verify_pasted_txt(
    gp_id: str, payload: VerifyTxtRequest, db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
    if gp is None or not gp.txt_report:
        raise HTTPException(status_code=404, detail="Reporte oficial no encontrado.")
    exact_match = payload.txt_report.strip().replace("\r\n", "\n") == gp.txt_report.strip().replace("\r\n", "\n")
    return {
        "authentic": exact_match,
        "security_seal": gp.security_seal,
        "message": (
            "AUTÉNTICO: el archivo .txt coincide bit a bit con la simulación oficial sellada."
            if exact_match
            else "ALTERADO: el texto pegado difiere del reporte oficial sellado en servidor."
        ),
    }

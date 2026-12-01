"""Teams, 7-role staff, R&D (6 car parts + 4 PU), Pit Crew training, PU pool, Scouting & .txt codecs."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from f1ms_engine.models import Driver, PitFocus, PowerUnitPart, ProjectKind
from f1ms_engine.operations import install_new_pu_component, train_pit_crew
from f1ms_engine.r_and_d import DevelopmentProjectRequest, execute_development_project
from f1ms_importers import export_team_txt, parse_team_txt
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from f1ms_api.auth.security import get_current_user, require_admin, require_manager_or_admin
from f1ms_api.db.orm_models import Championship, DevProjectLog, ScoutPoolEntry, TeamRecord, User
from f1ms_api.db.session import get_db
from f1ms_api.services.team_mapper import (
    apply_team_to_record,
    championship_rules_from_record,
    record_to_team,
    team_to_state_dict,
)

router = APIRouter(tags=["Teams, R&D, Pit Crew & Scouting"])


class DevelopPartRequest(BaseModel):
    target_category: str = Field(pattern="^(CAR|POWER_UNIT)$")
    part_name: str
    kind: ProjectKind = ProjectKind.DESIGN
    engineers_assigned: int = Field(default=6, ge=1, le=50)
    atr_hours: float = Field(default=0.0, ge=0.0, le=120.0)
    cfd_runs: int = Field(default=0, ge=0, le=60)
    intensive: bool = False


class TrainPitCrewRequest(BaseModel):
    focus: PitFocus = PitFocus.BALANCED


class InstallPuRequest(BaseModel):
    seat: int = Field(ge=1, le=2)
    component: PowerUnitPart


class ImportTxtRequest(BaseModel):
    championship_id: str | None = None
    raw_text: str


class HireCandidateRequest(BaseModel):
    target_seat: int = Field(default=1, ge=0, le=2)


def _assert_team_access(user: User, team_rec: TeamRecord) -> None:
    if user.role == "ADMIN":
        return
    if user.role == "MANAGER" and (user.team_id == team_rec.id or team_rec.manager_user_id == user.id):
        return
    raise HTTPException(status_code=403, detail="Solo el ADMIN o el Team Principal asignado puede gestionar esta escudería.")


def _serialize_team_detail(rec: TeamRecord, logs: list[DevProjectLog] | None = None) -> dict[str, Any]:
    team = record_to_team(rec)
    state = team_to_state_dict(team)
    return {
        "id": rec.id,
        "championship_id": rec.championship_id,
        "code": team.code,
        "name": team.name,
        "primary_color": team.primary_color,
        "secondary_color": team.secondary_color,
        "budget_usd": team.budget_usd,
        "cost_cap_spent_usd": team.cost_cap_spent_usd,
        "car_overall": team.car.overall,
        "pu_effective_power": team.power_unit.effective_power,
        "pending_grid_penalties": json.loads(rec.pending_grid_penalties_json or "{}"),
        **state,
        "dev_logs": [
            {
                "id": lg.id,
                "target_category": lg.target_category,
                "part_name": lg.part_name,
                "kind": lg.kind,
                "cost_usd": lg.cost_usd,
                "atr_spent": lg.atr_spent,
                "cfd_spent": lg.cfd_spent,
                "summary": lg.summary,
                "created_at": lg.created_at.isoformat(),
            }
            for lg in (logs or [])
        ],
    }


@router.get("/api/teams")
async def list_teams(
    championship_id: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    stmt = select(TeamRecord).order_by(TeamRecord.code)
    if championship_id:
        stmt = stmt.where(TeamRecord.championship_id == championship_id)
    recs = list((await db.execute(stmt)).scalars().all())
    return [_serialize_team_detail(r) for r in recs]


@router.get("/api/teams/{team_id}")
async def get_team(team_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if rec is None:
        raise HTTPException(status_code=404, detail="Escudería no encontrada.")
    logs = list(
        (await db.execute(select(DevProjectLog).where(DevProjectLog.team_id == rec.id).order_by(DevProjectLog.created_at.desc()).limit(20))).scalars().all()
    )
    return _serialize_team_detail(rec, logs)


@router.get("/api/teams/{team_id}/export-txt", response_class=PlainTextResponse)
async def export_team(team_id: str, db: AsyncSession = Depends(get_db)) -> str:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if rec is None:
        raise HTTPException(status_code=404, detail="Escudería no encontrada.")
    return export_team_txt(record_to_team(rec))


@router.post("/api/teams/import-txt-dry-run")
async def import_team_dry_run(
    payload: ImportTxtRequest, _: User = Depends(require_admin)
) -> dict[str, Any]:
    res = parse_team_txt(payload.raw_text)
    return {
        "valid": res.valid,
        "team_code": res.team_code,
        "team_name": res.team_name,
        "drivers_detected": res.drivers_detected,
        "warnings": res.warnings,
        "errors": res.errors,
    }


@router.post("/api/teams/import-txt-commit", status_code=status.HTTP_201_CREATED)
async def import_team_commit(
    payload: ImportTxtRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    if not payload.championship_id:
        raise HTTPException(status_code=400, detail="championship_id es obligatorio.")
    res = parse_team_txt(payload.raw_text)
    if not res.valid or res.parsed_team is None:
        raise HTTPException(status_code=400, detail={"errors": res.errors})
    team = res.parsed_team
    rec = TeamRecord(
        championship_id=payload.championship_id,
        code=team.code,
        name=team.name,
        primary_color=team.primary_color,
        secondary_color=team.secondary_color,
        budget_usd=team.budget_usd,
        state_json=json.dumps(team_to_state_dict(team), ensure_ascii=False),
    )
    db.add(rec)
    await db.commit()
    await db.refresh(rec)
    return _serialize_team_detail(rec)


@router.post("/api/teams/{team_id}/develop")
async def develop_part(
    team_id: str,
    payload: DevelopPartRequest,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if rec is None:
        raise HTTPException(status_code=404, detail="Escudería no encontrada.")
    _assert_team_access(user, rec)

    champ = (await db.execute(select(Championship).where(Championship.id == rec.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    team = record_to_team(rec)

    outcome = execute_development_project(
        team,
        DevelopmentProjectRequest(
            target_category=payload.target_category,
            part_name=payload.part_name,
            kind=payload.kind,
            engineers_assigned=payload.engineers_assigned,
            atr_hours=payload.atr_hours,
            cfd_runs=payload.cfd_runs,
            intensive=payload.intensive,
        ),
        rules,
    )
    if not outcome.accepted:
        raise HTTPException(status_code=400, detail=outcome.message)

    apply_team_to_record(team, rec)
    db.add(
        DevProjectLog(
            team_id=rec.id,
            target_category=payload.target_category,
            part_name=payload.part_name,
            kind=payload.kind.value,
            cost_usd=outcome.cost_usd,
            atr_spent=int(round(outcome.atr_spent)),
            cfd_spent=outcome.cfd_spent,
            summary=outcome.message,
        )
    )
    await db.commit()
    return {"outcome": asdict(outcome), "team": _serialize_team_detail(rec)}


@router.post("/api/teams/{team_id}/pit-crew/train")
async def train_team_pit_crew(
    team_id: str,
    payload: TrainPitCrewRequest,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if rec is None:
        raise HTTPException(status_code=404, detail="Escudería no encontrada.")
    _assert_team_access(user, rec)
    team = record_to_team(rec)
    rep = train_pit_crew(team, payload.focus)
    apply_team_to_record(team, rec)
    await db.commit()
    return {"report": {**asdict(rep), "focus": rep.focus.value}, "team": _serialize_team_detail(rec)}


@router.post("/api/teams/{team_id}/pu/install")
async def install_pu_unit(
    team_id: str,
    payload: InstallPuRequest,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    if rec is None:
        raise HTTPException(status_code=404, detail="Escudería no encontrada.")
    _assert_team_access(user, rec)

    champ = (await db.execute(select(Championship).where(Championship.id == rec.championship_id))).scalar_one()
    rules = championship_rules_from_record(champ)
    team = record_to_team(rec)
    pen_places, msg = install_new_pu_component(team, payload.component, rules)

    if pen_places > 0:
        pending = json.loads(rec.pending_grid_penalties_json or "{}")
        key = str(payload.seat)
        pending[key] = int(pending.get(key, 0)) + pen_places
        rec.pending_grid_penalties_json = json.dumps(pending)

    apply_team_to_record(team, rec)
    await db.commit()
    return {"grid_penalty_added": pen_places, "message": msg, "team": _serialize_team_detail(rec)}


@router.get("/api/championships/{champ_id}/scouting")
async def list_scouting_pool(
    champ_id: str,
    team_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = list(
        (await db.execute(select(ScoutPoolEntry).where(ScoutPoolEntry.championship_id == champ_id, ScoutPoolEntry.hired_by_team_id.is_(None)))).scalars().all()
    )
    active_tid = team_id or user.team_id
    result: list[dict[str, Any]] = []
    for r in rows:
        scouted_by = json.loads(r.scouted_by_json or "[]")
        is_revealed = user.role == "ADMIN" or (active_tid is not None and active_tid in scouted_by)
        result.append(
            {
                "id": r.id,
                "category": r.category,
                "name": r.name,
                "nationality": r.nationality,
                "age": r.age,
                "series": r.series,
                "estimated_overall": r.estimated_overall,
                "true_overall": r.true_overall if is_revealed else None,
                "potential": r.potential if is_revealed else None,
                "salary_demand_usd": r.salary_demand_usd,
                "attributes": json.loads(r.attributes_json or "{}") if is_revealed else None,
                "scouted": is_revealed,
            }
        )
    return result


@router.post("/api/teams/{team_id}/scouting/scout/{cand_id}")
async def scout_candidate(
    team_id: str,
    cand_id: str,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    cand = (await db.execute(select(ScoutPoolEntry).where(ScoutPoolEntry.id == cand_id))).scalar_one_or_none()
    if rec is None or cand is None:
        raise HTTPException(status_code=404, detail="Escudería o candidato no encontrado.")
    _assert_team_access(user, rec)

    scouted_by = json.loads(cand.scouted_by_json or "[]")
    if rec.id not in scouted_by:
        scouted_by.append(rec.id)
        cand.scouted_by_json = json.dumps(scouted_by)
        rec.budget_usd = max(0, rec.budget_usd - 150_000)
        await db.commit()

    return {
        "id": cand.id,
        "name": cand.name,
        "category": cand.category,
        "true_overall": cand.true_overall,
        "potential": cand.potential,
        "attributes": json.loads(cand.attributes_json or "{}"),
        "message": f"Informe del Equipo de Perfilado completado para {cand.name}.",
    }


@router.post("/api/teams/{team_id}/scouting/hire/{cand_id}")
async def hire_candidate(
    team_id: str,
    cand_id: str,
    payload: HireCandidateRequest,
    user: User = Depends(require_manager_or_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rec = (await db.execute(select(TeamRecord).where(TeamRecord.id == team_id))).scalar_one_or_none()
    cand = (await db.execute(select(ScoutPoolEntry).where(ScoutPoolEntry.id == cand_id))).scalar_one_or_none()
    if rec is None or cand is None or cand.hired_by_team_id is not None:
        raise HTTPException(status_code=404, detail="Candidato no disponible.")
    _assert_team_access(user, rec)

    team = record_to_team(rec)
    signing_fee = cand.salary_demand_usd
    if team.budget_usd < signing_fee:
        raise HTTPException(status_code=400, detail=f"Presupuesto insuficiente (${signing_fee:,} requeridos).")
    team.budget_usd -= signing_fee
    attrs = json.loads(cand.attributes_json or "{}")

    if cand.category == "DRIVER":
        if payload.target_seat in (1, 2):
            for existing in team.drivers:
                if existing.seat == payload.target_seat:
                    existing.seat = 0
        code = "".join(c for c in cand.name.split()[-1].upper() if c.isalpha())[:3] or "NEW"
        team.drivers.append(
            Driver(
                id=f"{team.code.lower()}-{code.lower()}-{cand.age}",
                code=code,
                name=cand.name,
                number=90 + len(team.drivers),
                nationality=cand.nationality,
                age=cand.age,
                potential=cand.potential,
                seat=payload.target_seat,
                qua=attrs.get("qua", cand.true_overall),
                pac=attrs.get("pac", cand.true_overall),
                ovt=attrs.get("ovt", cand.true_overall),
                def_rating=attrs.get("def_rating", cand.true_overall),
                tyr=attrs.get("tyr", cand.true_overall),
                wet=attrs.get("wet", cand.true_overall),
                str_start=attrs.get("str_start", cand.true_overall),
                con=attrs.get("con", cand.true_overall),
                fbk=attrs.get("fbk", cand.true_overall),
                salary_usd=cand.salary_demand_usd,
            )
        )
    elif cand.category == "TECHNICAL_CHIEF":
        p = attrs.get("primary", cand.true_overall)
        team.technical_chief.name = cand.name
        team.technical_chief.age = cand.age
        team.technical_chief.chassis_skill = p
        team.technical_chief.suspension_skill = attrs.get("secondary", p)
        team.technical_chief.integration_skill = p
        team.technical_chief.reliability_skill = p
        team.technical_chief.leadership = attrs.get("leadership", p)
    elif cand.category == "HEAD_OF_AERO":
        p = attrs.get("primary", cand.true_overall)
        team.head_of_aero.name = cand.name
        team.head_of_aero.age = cand.age
        team.head_of_aero.high_speed_aero = p
        team.head_of_aero.low_speed_aero = attrs.get("secondary", p)
        team.head_of_aero.drs_efficiency = p
        team.head_of_aero.dirty_air_control = attrs.get("leadership", p)
        team.head_of_aero.quality_control = p
    elif cand.category == "SPORTING_DIRECTOR":
        p = attrs.get("primary", cand.true_overall)
        team.sporting_director.name = cand.name
        team.sporting_director.age = cand.age
        team.sporting_director.pit_ops = p
        team.sporting_director.strategy_rules = attrs.get("secondary", p)
        team.sporting_director.training_skill = p
        team.sporting_director.fatigue_management = attrs.get("leadership", p)
    elif cand.category == "RACE_ENGINEER":
        p = attrs.get("primary", cand.true_overall)
        target_eng = team.engineer_for_seat(1 if payload.target_seat != 2 else 2)
        target_eng.name = cand.name
        target_eng.age = cand.age
        target_eng.setup_feedback = p
        target_eng.communication = attrs.get("secondary", p)
        target_eng.race_management = attrs.get("leadership", p)
        target_eng.driver_affinity = 55.0

    cand.hired_by_team_id = rec.id
    apply_team_to_record(team, rec)
    await db.commit()
    return {"message": f"{cand.name} ({cand.category}) fichado por {team.name}.", "team": _serialize_team_detail(rec)}

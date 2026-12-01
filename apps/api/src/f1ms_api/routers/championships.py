"""Championships, real 64-circuit catalog (F1 2000–2026 + FIA Grade 1 + North American Ovals), Jolpica-F1 importer, WDC/WCC standings, and season rollover."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import asdict
from typing import Any

from f1ms_engine.models import ChampionshipRules, EraPreset
from f1ms_engine.operations import generate_scouting_pool, rollover_season
from f1ms_importers import (
    CIRCUITS_CATALOG,
    get_circuit,
    get_offline_season_preset,
    import_season_from_jolpica,
)
from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import defer

from f1ms_api.auth.security import require_admin
from f1ms_api.config import get_settings
from f1ms_api.db.orm_models import (
    Championship,
    GrandPrixRecord,
    ScoutPoolEntry,
    SeasonArchive,
    StrategySubmission,
    TeamRecord,
    User,
)
from f1ms_api.db.session import get_db
from f1ms_api.services.gp_service import compute_wdc_wcc_standings
from f1ms_api.services.team_mapper import (
    apply_team_to_record,
    championship_rules_from_record,
    record_to_team,
    team_to_state_dict,
)

router = APIRouter(tags=["Championships & Circuits"])


class CreateChampionshipRequest(BaseModel):
    name: str = Field(min_length=3, max_length=140)
    season_year: int = Field(default=2025, ge=1950, le=2100)
    era: EraPreset = EraPreset.F1_2024_2026
    circuit_slugs: list[str] = Field(
        default_factory=lambda: ["bahrain", "jeddah", "melbourne", "suzuka", "barcelona", "monaco", "silverstone", "spa", "monza", "interlagos"],
        min_length=1,
        max_length=64,
    )
    sprint_slugs: list[str] = Field(default_factory=lambda: ["spa", "interlagos"], max_length=64)

    @field_validator("name")
    @classmethod
    def _v_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 3 or len(cleaned) > 140:
            raise ValueError("El nombre del campeonato debe tener entre 3 y 140 caracteres no vacíos.")
        return cleaned

    @field_validator("circuit_slugs")
    @classmethod
    def _v_circuits(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("Debes incluir al menos un circuito en el campeonato.")
        unknown = [s for s in v if get_circuit(s) is None]
        if unknown:
            raise ValueError(f"Circuito(s) no reconocido(s) en el catálogo: {', '.join(unknown)}.")
        return [s.lower().strip() for s in v]


class ImportSeasonRequest(BaseModel):
    season_year: int = Field(default=2025, ge=1950, le=2030)
    name: str | None = None
    offline_only: bool = False
    max_rounds: int = Field(default=24, ge=3, le=26)


class UpdateRulesRequest(BaseModel):
    era: EraPreset | None = None
    race_points: list[int] | None = None
    sprint_points: list[int] | None = None
    fastest_lap_point: bool | None = None
    require_two_dry_compounds: bool | None = None
    drs_enabled: bool | None = None
    refueling_enabled: bool | None = None
    pu_quotas: dict[str, int] | None = None
    cost_cap_usd: int | None = None


class RolloverRequest(BaseModel):
    regulation_change_severity: float = Field(default=0.15, ge=0.0, le=0.45)


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "championship"


async def _seed_scouting_pool(db: AsyncSession, champ_id: str, seed: int) -> None:
    pool = generate_scouting_pool(seed=seed, count=16)
    for cand in pool:
        db.add(
            ScoutPoolEntry(
                championship_id=champ_id,
                candidate_code=cand.id,
                category=cand.category,
                name=cand.name,
                nationality=cand.nationality,
                age=cand.age,
                series=cand.series,
                estimated_overall=int(round(cand.estimated_overall)),
                true_overall=int(round(cand.true_overall)),
                potential=cand.potential,
                salary_demand_usd=cand.salary_demand_usd,
                attributes_json=json.dumps(cand.attributes),
                scouted_by_json="[]",
            )
        )


@router.get("/api/circuits")
async def list_circuits(response: Response) -> list[dict[str, Any]]:
    response.headers["Cache-Control"] = "public, max-age=3600"
    return [
        {
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "country": c.country,
            "laps": c.laps,
            "lap_length_km": c.lap_length_km,
            "base_lap_time_s": c.base_lap_time_s,
            "pit_lane_loss_s": c.pit_lane_loss_s,
            "tyre_abrasion": c.tyre_abrasion,
            "overtaking_difficulty": c.overtaking_difficulty,
            "rain_probability": c.rain_probability,
            "sc_probability": c.sc_probability,
            "drs_zones": c.drs_zones,
            "ideal_setup": c.ideal_setup.as_dict(),
            "svg_points": c.svg_points,
            "fia_grade": c.fia_grade,
            "category": c.category,
            "f1_years": c.f1_years,
            "sector_landmarks": list(c.sector_landmarks),
        }
        for c in CIRCUITS_CATALOG
    ]


@router.get("/api/championships")
async def list_championships(db: AsyncSession = Depends(get_db)) -> list[dict[str, Any]]:
    champs = list((await db.execute(select(Championship).order_by(Championship.created_at.desc()))).scalars().all())
    return [
        {
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "season_year": c.season_year,
            "era": c.era,
            "status": c.status,
            "rules": json.loads(c.rules_json or "{}"),
        }
        for c in champs
    ]


@router.post("/api/championships", status_code=status.HTTP_201_CREATED)
async def create_championship(
    payload: CreateChampionshipRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    rules = ChampionshipRules.for_era(payload.era)
    base_slug = _slugify(f"{payload.name}-{payload.season_year}")
    slug = base_slug
    idx = 2
    while (await db.execute(select(Championship).where(Championship.slug == slug))).scalar_one_or_none():
        slug = f"{base_slug}-{idx}"
        idx += 1

    champ = Championship(
        slug=slug,
        name=payload.name.strip(),
        season_year=payload.season_year,
        era=payload.era.value,
        rules_json=json.dumps(asdict(rules), ensure_ascii=False),
    )
    db.add(champ)
    await db.flush()

    sprint_set = {s.lower().strip() for s in payload.sprint_slugs}
    resolved_circuits = [get_circuit(cslug) for cslug in payload.circuit_slugs]
    country_counts = Counter(c.country for c in resolved_circuits if c is not None)
    for rnd, circ in enumerate(resolved_circuits, start=1):
        assert circ is not None
        gp_label = (
            f"GP de {circ.name}"
            if country_counts[circ.country] > 1
            else f"Gran Premio de {circ.country}"
        )
        db.add(
            GrandPrixRecord(
                championship_id=champ.id,
                round_number=rnd,
                gp_name=gp_label,
                circuit_slug=circ.slug,
                is_sprint=circ.slug in sprint_set,
                seed=payload.season_year * 100 + rnd,
            )
        )

    await _seed_scouting_pool(db, champ.id, payload.season_year)
    await db.commit()
    await db.refresh(champ)
    return {"id": champ.id, "slug": champ.slug, "name": champ.name, "season_year": champ.season_year, "era": champ.era}


async def _persist_imported_bundle(
    db: AsyncSession, bundle: Any, custom_name: str | None, max_rounds: int
) -> dict[str, Any]:
    rules = ChampionshipRules.for_era(bundle.era)
    name = (custom_name or f"Mundial F1 {bundle.season_year}").strip()
    base_slug = _slugify(f"{name}-{bundle.season_year}")
    slug = base_slug
    i = 2
    while (await db.execute(select(Championship).where(Championship.slug == slug))).scalar_one_or_none():
        slug = f"{base_slug}-{i}"
        i += 1

    champ = Championship(
        slug=slug,
        name=name,
        season_year=bundle.season_year,
        era=bundle.era.value,
        rules_json=json.dumps(asdict(rules), ensure_ascii=False),
    )
    db.add(champ)
    await db.flush()

    for team in bundle.teams:
        db.add(
            TeamRecord(
                championship_id=champ.id,
                code=team.code,
                name=team.name,
                primary_color=team.primary_color,
                secondary_color=team.secondary_color,
                budget_usd=team.budget_usd,
                cost_cap_spent_usd=0,
                state_json=json.dumps(team_to_state_dict(team), ensure_ascii=False),
            )
        )

    for ev in bundle.calendar[:max_rounds]:
        db.add(
            GrandPrixRecord(
                championship_id=champ.id,
                round_number=ev["round"],
                gp_name=ev["gp_name"],
                circuit_slug=ev["circuit_slug"],
                is_sprint=bool(ev.get("is_sprint", False)),
                seed=bundle.season_year * 100 + int(ev["round"]),
            )
        )

    await _seed_scouting_pool(db, champ.id, bundle.season_year)
    await db.commit()
    return {
        "id": champ.id,
        "slug": champ.slug,
        "name": champ.name,
        "season_year": champ.season_year,
        "era": champ.era,
        "source": bundle.source,
        "teams_created": len(bundle.teams),
        "rounds_created": min(len(bundle.calendar), max_rounds),
        "warnings": bundle.warnings,
    }


@router.post("/api/championships/import-season", status_code=status.HTTP_201_CREATED)
async def import_season(
    payload: ImportSeasonRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    if payload.offline_only:
        bundle = get_offline_season_preset(payload.season_year)
    else:
        bundle = await import_season_from_jolpica(payload.season_year)
    return await _persist_imported_bundle(db, bundle, payload.name, payload.max_rounds)


@router.post("/api/championships/demo-seed", status_code=status.HTTP_201_CREATED)
async def demo_seed(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    if get_settings().app_env.lower() not in ("development", "dev", "test", "testing"):
        raise HTTPException(status_code=404, detail="Not Found")
    bundle = get_offline_season_preset(2025)
    return await _persist_imported_bundle(db, bundle, "F1MS World Championship 2025", max_rounds=10)


@router.get("/api/championships/{champ_id}/overview")
async def championship_overview(champ_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    champ = (await db.execute(select(Championship).where(Championship.id == champ_id))).scalar_one_or_none()
    if champ is None:
        raise HTTPException(status_code=404, detail="Campeonato no encontrado.")

    team_recs = list(
        (await db.execute(select(TeamRecord).where(TeamRecord.championship_id == champ.id).order_by(TeamRecord.code))).scalars().all()
    )
    gps = list(
        (
            await db.execute(
                select(GrandPrixRecord)
                .options(
                    defer(GrandPrixRecord.snapshots_json),
                    defer(GrandPrixRecord.txt_report),
                    defer(GrandPrixRecord.events_json),
                    defer(GrandPrixRecord.pit_stops_json),
                    defer(GrandPrixRecord.chronicle_json),
                    defer(GrandPrixRecord.practice_json),
                )
                .where(GrandPrixRecord.championship_id == champ.id)
                .order_by(GrandPrixRecord.round_number)
            )
        ).scalars().all()
    )

    wdc, wcc = compute_wdc_wcc_standings(team_recs, gps)
    completed = sum(1 for g in gps if g.status == "FINISHED")

    calendar_items = []
    for g in gps:
        circ = get_circuit(g.circuit_slug)
        winner_info = None
        if g.result_json:
            res = json.loads(g.result_json)
            if res:
                winner_info = {"driver_code": res[0]["driver_code"], "driver_name": res[0]["driver_name"], "team_code": res[0]["team_code"], "team_color": res[0]["team_color"]}
        calendar_items.append(
            {
                "id": g.id,
                "round_number": g.round_number,
                "gp_name": g.gp_name,
                "circuit_slug": g.circuit_slug,
                "circuit_name": circ.name if circ else g.circuit_slug,
                "country": circ.country if circ else "",
                "laps": circ.laps if circ else 55,
                "is_sprint": g.is_sprint,
                "status": g.status,
                "weather_summary": g.weather_summary,
                "winner": winner_info,
                "security_seal": g.security_seal,
            }
        )

    return {
        "championship": {
            "id": champ.id,
            "slug": champ.slug,
            "name": champ.name,
            "season_year": champ.season_year,
            "era": champ.era,
            "status": champ.status,
            "rules": json.loads(champ.rules_json or "{}"),
            "completed_rounds": completed,
            "total_rounds": len(gps),
        },
        "wdc": wdc,
        "wcc": wcc,
        "calendar": calendar_items,
    }


@router.put("/api/championships/{champ_id}/rules")
async def update_rules(
    champ_id: str,
    payload: UpdateRulesRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    champ = (await db.execute(select(Championship).where(Championship.id == champ_id))).scalar_one_or_none()
    if champ is None:
        raise HTTPException(status_code=404, detail="Campeonato no encontrado.")

    rules = championship_rules_from_record(champ)
    if payload.era is not None and payload.era.value != champ.era:
        rules = ChampionshipRules.for_era(payload.era)
        champ.era = payload.era.value

    for field_name in (
        "race_points",
        "sprint_points",
        "fastest_lap_point",
        "require_two_dry_compounds",
        "drs_enabled",
        "refueling_enabled",
        "pu_quotas",
        "cost_cap_usd",
    ):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(rules, field_name, val)

    champ.rules_json = json.dumps(asdict(rules), ensure_ascii=False)
    await db.commit()
    return {"id": champ.id, "era": champ.era, "rules": asdict(rules)}


@router.get("/api/championships/{champ_id}/history")
async def get_championship_history(champ_id: str, db: AsyncSession = Depends(get_db)) -> list[dict[str, Any]]:
    champ = (await db.execute(select(Championship).where(Championship.id == champ_id))).scalar_one_or_none()
    if champ is None:
        raise HTTPException(status_code=404, detail="Campeonato no encontrado.")
    archives = list(
        (
            await db.execute(
                select(SeasonArchive)
                .where(SeasonArchive.championship_id == champ.id)
                .order_by(SeasonArchive.season_year.desc(), SeasonArchive.archived_at.desc())
            )
        ).scalars().all()
    )
    return [
        {
            "id": a.id,
            "season_year": a.season_year,
            "era": a.era,
            "completed_rounds": a.completed_rounds,
            "total_rounds": a.total_rounds,
            "champion_driver_code": a.champion_driver_code,
            "champion_driver_name": a.champion_driver_name,
            "champion_team_code": a.champion_team_code,
            "champion_team_name": a.champion_team_name,
            "wdc": json.loads(a.wdc_json or "[]"),
            "wcc": json.loads(a.wcc_json or "[]"),
            "archived_at": a.archived_at.isoformat(),
        }
        for a in archives
    ]


@router.post("/api/championships/{champ_id}/rollover")
async def execute_season_rollover(
    champ_id: str,
    payload: RolloverRequest,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    champ = (await db.execute(select(Championship).where(Championship.id == champ_id))).scalar_one_or_none()
    if champ is None:
        raise HTTPException(status_code=404, detail="Campeonato no encontrado.")

    team_recs = list(
        (await db.execute(select(TeamRecord).where(TeamRecord.championship_id == champ.id))).scalars().all()
    )
    gps = list(
        (
            await db.execute(
                select(GrandPrixRecord)
                .options(
                    defer(GrandPrixRecord.snapshots_json),
                    defer(GrandPrixRecord.txt_report),
                    defer(GrandPrixRecord.events_json),
                    defer(GrandPrixRecord.pit_stops_json),
                    defer(GrandPrixRecord.chronicle_json),
                    defer(GrandPrixRecord.practice_json),
                )
                .where(GrandPrixRecord.championship_id == champ.id)
            )
        ).scalars().all()
    )
    if any(g.status == "SIMULATING" for g in gps):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede ejecutar el salto de temporada mientras haya un Gran Premio en simulación.",
        )
    wdc, wcc = compute_wdc_wcc_standings(team_recs, gps)
    wcc_order = [row["team_code"] for row in wcc]

    rules = championship_rules_from_record(champ)
    teams = [record_to_team(r) for r in team_recs]
    report = rollover_season(teams, wcc_order, payload.regulation_change_severity, rules)

    # Archive finished season snapshot before wiping GPs for the next year
    completed_rounds = sum(1 for g in gps if g.status == "FINISHED")
    top_drv = wdc[0] if wdc else None
    top_team = wcc[0] if wcc else None
    archive = SeasonArchive(
        championship_id=champ.id,
        season_year=champ.season_year,
        era=champ.era,
        completed_rounds=completed_rounds,
        total_rounds=len(gps),
        champion_driver_code=top_drv["driver_code"] if top_drv else None,
        champion_driver_name=top_drv["driver_name"] if top_drv else None,
        champion_team_code=top_team["team_code"] if top_team else None,
        champion_team_name=top_team["team_name"] if top_team else None,
        wdc_json=json.dumps(wdc, ensure_ascii=False),
        wcc_json=json.dumps(wcc, ensure_ascii=False),
        rollover_report_json=json.dumps(report, ensure_ascii=False),
    )
    db.add(archive)

    rec_by_code = {r.code: r for r in team_recs}
    for team in teams:
        rec = rec_by_code[team.code]
        rec.pending_grid_penalties_json = "{}"
        apply_team_to_record(team, rec)

    # Clear previous season's submitted strategies and un-hired scouting pool entries
    gp_ids = [g.id for g in gps]
    if gp_ids:
        await db.execute(delete(StrategySubmission).where(StrategySubmission.grand_prix_id.in_(gp_ids)))
    await db.execute(
        delete(ScoutPoolEntry).where(
            ScoutPoolEntry.championship_id == champ.id,
            ScoutPoolEntry.hired_by_team_id.is_(None),
        )
    )

    champ.season_year += 1
    # Reset GPs for the new season
    for gp in gps:
        gp.status = "SCHEDULED"
        gp.seed = champ.season_year * 100 + gp.round_number
        gp.weather_summary = None
        gp.practice_json = None
        gp.qualifying_json = None
        gp.sprint_json = None
        gp.result_json = None
        gp.snapshots_json = None
        gp.events_json = None
        gp.pit_stops_json = None
        gp.chronicle_json = None
        gp.txt_report = None
        gp.fastest_lap_driver = None
        gp.fastest_lap_time_s = None
        gp.driver_of_the_day = None
        gp.security_seal = None
        gp.prev_chain_hash = None
        gp.pre_gp_hash = None
        gp.result_hash = None
        gp.blocked_resim_attempts = 0

    await _seed_scouting_pool(db, champ.id, champ.season_year)
    await db.commit()
    return {
        "new_season_year": champ.season_year,
        "archived_season_id": archive.id,
        "rollover_report": report,
    }

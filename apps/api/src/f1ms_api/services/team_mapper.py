"""Serialization between ORM JSON blobs, f1ms_engine domain objects, and HMAC-SHA256 seals."""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict
from typing import Any

from f1ms_engine.models import (
    CarPlan,
    CarSetup,
    CarSpec,
    ChampionshipRules,
    Compound,
    Driver,
    EngineeringDept,
    EngineMode,
    EraPreset,
    ErsMode,
    HeadOfAero,
    PaceMode,
    PitCrew,
    PitFocus,
    PowerUnitSpec,
    RaceEngineer,
    ScoutingDept,
    SponsorContract,
    SportingDirector,
    Team,
    TeamStrategySheet,
    TechnicalChief,
)

from f1ms_api.auth.security import get_validated_secret_key
from f1ms_api.db.orm_models import Championship, TeamRecord


def team_to_state_dict(team: Team) -> dict[str, Any]:
    return {
        "drivers": [asdict(d) for d in team.drivers],
        "technical_chief": asdict(team.technical_chief),
        "head_of_aero": asdict(team.head_of_aero),
        "sporting_director": asdict(team.sporting_director),
        "race_engineers": [asdict(e) for e in team.race_engineers],
        "engineering": asdict(team.engineering),
        "scouting": asdict(team.scouting),
        "pit_crew": {
            **asdict(team.pit_crew),
            "training_focus": team.pit_crew.training_focus.value,
        },
        "car": asdict(team.car),
        "power_unit": asdict(team.power_unit),
        "sponsors": [asdict(s) for s in team.sponsors],
    }


def record_to_team(rec: TeamRecord) -> Team:
    data = json.loads(rec.state_json or "{}")
    pit_raw = dict(data.get("pit_crew") or {})
    focus_val = pit_raw.pop("training_focus", PitFocus.BALANCED.value)
    pit_crew = PitCrew(**pit_raw, training_focus=PitFocus(focus_val)) if pit_raw else PitCrew()

    return Team(
        id=rec.id,
        code=rec.code,
        name=rec.name,
        primary_color=rec.primary_color,
        secondary_color=rec.secondary_color,
        budget_usd=rec.budget_usd,
        cost_cap_spent_usd=rec.cost_cap_spent_usd,
        drivers=[Driver(**d) for d in data.get("drivers", [])],
        technical_chief=TechnicalChief(**data["technical_chief"]) if data.get("technical_chief") else TechnicalChief("Dir. Técnico"),
        head_of_aero=HeadOfAero(**data["head_of_aero"]) if data.get("head_of_aero") else HeadOfAero("Jefe Aero"),
        sporting_director=SportingDirector(**data["sporting_director"]) if data.get("sporting_director") else SportingDirector("Dir. Deportivo"),
        race_engineers=[RaceEngineer(**e) for e in data.get("race_engineers", [])]
        or [RaceEngineer("Ing. Carrera #1", 1), RaceEngineer("Ing. Carrera #2", 2)],
        engineering=EngineeringDept(**data["engineering"]) if data.get("engineering") else EngineeringDept(),
        scouting=ScoutingDept(**data["scouting"]) if data.get("scouting") else ScoutingDept(),
        pit_crew=pit_crew,
        car=CarSpec(**data["car"]) if data.get("car") else CarSpec(),
        power_unit=PowerUnitSpec(**data["power_unit"]) if data.get("power_unit") else PowerUnitSpec(),
        sponsors=[SponsorContract(**s) for s in data.get("sponsors", [])],
    )


def apply_team_to_record(team: Team, rec: TeamRecord) -> None:
    rec.code = team.code
    rec.name = team.name
    rec.primary_color = team.primary_color
    rec.secondary_color = team.secondary_color
    rec.budget_usd = team.budget_usd
    rec.cost_cap_spent_usd = team.cost_cap_spent_usd
    rec.state_json = json.dumps(team_to_state_dict(team), ensure_ascii=False)


def championship_rules_from_record(champ: Championship) -> ChampionshipRules:
    raw = json.loads(champ.rules_json or "{}")
    if not raw:
        return ChampionshipRules.for_era(EraPreset(champ.era))
    era = EraPreset(raw.get("era", champ.era))
    base = ChampionshipRules.for_era(era)
    for k in (
        "race_points",
        "sprint_points",
        "fastest_lap_point",
        "fastest_lap_top_n",
        "require_two_dry_compounds",
        "drs_enabled",
        "refueling_enabled",
        "pu_quotas",
        "grid_penalty_first_extra",
        "grid_penalty_next_extra",
        "cost_cap_usd",
        "base_atr_hours",
        "reliability_failure_scale",
    ):
        if k in raw:
            setattr(base, k, raw[k])
    return base


def strategy_to_dict(sheet: TeamStrategySheet) -> dict[str, Any]:
    return {
        "team_code": sheet.team_code,
        "car_plans": {
            str(seat): {
                "seat": plan.seat,
                "driver_code": plan.driver_code,
                "start_compound": plan.start_compound.value,
                "pace": plan.pace.value,
                "ers": plan.ers.value,
                "engine": plan.engine.value,
                "fuel_load_kg": plan.fuel_load_kg,
                "setup": plan.setup.as_dict(),
            }
            for seat, plan in sheet.car_plans.items()
        },
        "raw_orders": list(sheet.raw_orders),
        "grid_penalties": {str(k): v for k, v in sheet.grid_penalties.items()},
    }


def strategy_from_dict(data: dict[str, Any], fallback_code: str = "") -> TeamStrategySheet:
    plans: dict[int, CarPlan] = {}
    for seat_str, pdata in (data.get("car_plans") or {}).items():
        seat = int(seat_str)
        plans[seat] = CarPlan(
            seat=seat,
            driver_code=pdata.get("driver_code", f"C{seat}"),
            start_compound=Compound(pdata.get("start_compound", "Medium")),
            pace=PaceMode(pdata.get("pace", "Standard")),
            ers=ErsMode(pdata.get("ers", "Neutral")),
            engine=EngineMode(pdata.get("engine", "Standard")),
            fuel_load_kg=float(pdata.get("fuel_load_kg", 105.0)),
            setup=CarSetup(**(pdata.get("setup") or {})),
        )
    pens = {int(k): int(v) for k, v in (data.get("grid_penalties") or {}).items()}
    return TeamStrategySheet(
        team_code=data.get("team_code") or fallback_code,
        car_plans=plans,
        raw_orders=list(data.get("raw_orders") or []),
        grid_penalties=pens,
    )


def sha256_short(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return "SHA256-" + hashlib.sha256(canonical).hexdigest()[:24]


def compute_gp_security_seal(
    gp_id: str,
    seed: int,
    prev_chain_hash: str,
    pre_gp_hash: str,
    result_hash: str,
) -> str:
    secret = get_validated_secret_key().encode("utf-8")
    msg = f"{gp_id}|{seed}|{prev_chain_hash}|{pre_gp_hash}|{result_hash}".encode()
    digest = hmac.new(secret, msg, hashlib.sha256).hexdigest().upper()
    return f"F1MS-SEAL-{digest[0:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"

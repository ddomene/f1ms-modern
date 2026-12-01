"""R&D engine: Design, Manufacture & Research for 6 Car Parts + 4 Power Unit Parts (Works vs Customer)."""

from __future__ import annotations

from dataclasses import dataclass

from f1ms_engine.models import (
    AERO_PARTS,
    ChampionshipRules,
    PartType,
    PowerUnitPart,
    ProjectKind,
    Team,
)


@dataclass(slots=True)
class DevelopmentProjectRequest:
    target_category: str  # "CAR" | "POWER_UNIT"
    part_name: str  # PartType.value or PowerUnitPart.value or "cooling_package" | "ers_mapping"
    kind: ProjectKind
    engineers_assigned: int
    atr_hours: float = 0.0
    cfd_runs: int = 0
    intensive: bool = False


@dataclass(slots=True)
class DevelopmentOutcome:
    accepted: bool
    message: str
    cost_usd: int = 0
    atr_spent: float = 0.0
    cfd_spent: int = 0
    rating_gain: float = 0.0
    research_gain: float = 0.0
    new_part_rating: float = 0.0
    new_spec_version: int = 1
    gps_required: int = 1


_CAR_PART_COSTS: dict[str, int] = {
    PartType.FRONT_WING.value: 1_200_000,
    PartType.REAR_WING.value: 1_150_000,
    PartType.FLOOR.value: 1_900_000,
    PartType.SIDEPODS.value: 1_350_000,
    PartType.CHASSIS.value: 1_800_000,
    PartType.SUSPENSION.value: 1_250_000,
}

_PU_PART_COSTS: dict[str, int] = {
    PowerUnitPart.ICE.value: 2_600_000,
    PowerUnitPart.TURBO.value: 1_750_000,
    PowerUnitPart.ERS.value: 1_950_000,
    PowerUnitPart.GEARBOX.value: 1_450_000,
    "cooling_package": 950_000,
    "ers_mapping": 900_000,
    "reliability": 1_100_000,
}


def compute_atr_allocation(constructor_position: int, total_teams: int, base_atr: float = 100.0) -> tuple[float, int]:
    """FIA sliding-scale ATR wind-tunnel hours & CFD runs: lower WCC position gets more aero time."""
    if total_teams <= 1:
        return round(base_atr, 1), 40
    ratio = (constructor_position - 1) / max(1, total_teams - 1)
    # 1st place gets 70%, last place gets 115%
    scale = 0.70 + ratio * 0.45
    return round(base_atr * scale, 1), int(round(40 * scale))


def execute_development_project(
    team: Team,
    req: DevelopmentProjectRequest,
    rules: ChampionshipRules,
) -> DevelopmentOutcome:
    """Validate and execute a Design, Manufacture, or Research project respecting staff roles & Cost Cap."""
    eng = team.engineering
    if req.engineers_assigned < 1 or req.engineers_assigned > eng.engineers_count:
        return DevelopmentOutcome(
            accepted=False,
            message=f"Ingenieros asignados fuera de rango (disponibles: {eng.engineers_count}).",
        )

    if req.atr_hours > eng.atr_hours_remaining or req.cfd_runs > eng.cfd_runs_remaining:
        return DevelopmentOutcome(
            accepted=False,
            message="No hay suficientes horas de túnel de viento (ATR) o corridas CFD disponibles.",
        )

    # Customer teams cannot redesign core works PU hardware, only cooling / ERS maps / reliability
    if req.target_category == "POWER_UNIT":
        core_pu = {p.value for p in PowerUnitPart}
        if req.part_name in core_pu and not team.power_unit.is_works_manufacturer:
            return DevelopmentOutcome(
                accepted=False,
                message=(
                    f"{team.name} es equipo cliente de {team.power_unit.supplier_name}: "
                    "solo puede desarrollar mapas ERS (ers_mapping), refrigeración (cooling_package) y fiabilidad (reliability)."
                ),
            )
        base_cost = _PU_PART_COSTS.get(req.part_name, 1_500_000)
    else:
        base_cost = _CAR_PART_COSTS.get(req.part_name, 1_400_000)

    if req.kind == ProjectKind.MANUFACTURE:
        cost = int(base_cost * 0.42)
    elif req.kind == ProjectKind.RESEARCH:
        cost = int(base_cost * 0.85)
    else:
        cost = int(base_cost * (1.35 if req.intensive else 1.0))

    if team.budget_usd < cost:
        return DevelopmentOutcome(
            accepted=False,
            message=f"Presupuesto insuficiente: requiere ${cost:,} (disponible ${team.budget_usd:,}).",
        )

    if team.cost_cap_spent_usd + cost > rules.cost_cap_usd:
        return DevelopmentOutcome(
            accepted=False,
            message=(
                f"Este proyecto infringiría el Cost Cap FIA (${rules.cost_cap_usd:,}). "
                f"Gastado actual: ${team.cost_cap_spent_usd:,}."
            ),
        )

    # Staff impact: Head of Aero leads Aero parts; Technical Chief leads Mechanical & PU integration
    if req.target_category == "CAR" and req.part_name in {p.value for p in AERO_PARTS}:
        lead_skill = (
            0.55 * team.head_of_aero.overall
            + 0.25 * team.head_of_aero.quality_control
            + 0.20 * team.technical_chief.integration_skill
        )
    else:
        lead_skill = (
            0.60 * team.technical_chief.overall
            + 0.25 * team.technical_chief.reliability_skill
            + 0.15 * team.engineering.design_speed
        )

    engineer_boost = 0.65 + (req.engineers_assigned / max(1, eng.engineers_count)) * 0.55
    atr_boost = 1.0 + min(0.65, req.atr_hours * 0.015 + req.cfd_runs * 0.012)
    intensity_mult = 1.25 if req.intensive else 1.0
    factory_mult = 0.90 + eng.factory_level * 0.06

    base_gain = (1.15 + (lead_skill / 100.0) * 1.45) * engineer_boost * atr_boost * intensity_mult * factory_mult

    # Deduct resources
    team.budget_usd -= cost
    team.cost_cap_spent_usd += cost
    eng.atr_hours_remaining = round(max(0.0, eng.atr_hours_remaining - req.atr_hours), 1)
    eng.cfd_runs_remaining = max(0, eng.cfd_runs_remaining - req.cfd_runs)

    gps_required = max(1, round(3 - (eng.design_speed / 55.0) - (0.5 if req.intensive else 0.0)))

    if req.kind == ProjectKind.RESEARCH:
        r_gain = round(base_gain * 1.15, 2)
        if req.target_category == "CAR":
            cur = team.car.next_season_research.get(req.part_name, 0.0)
            team.car.next_season_research[req.part_name] = round(cur + r_gain, 2)
            cur_rating = team.car.get_part(PartType(req.part_name))
        else:
            cur = team.power_unit.next_season_research.get(req.part_name, 0.0)
            team.power_unit.next_season_research[req.part_name] = round(cur + r_gain, 2)
            cur_rating = float(getattr(team.power_unit, req.part_name, 75.0))
        return DevelopmentOutcome(
            accepted=True,
            message=f"Investigación completada en {req.part_name}: +{r_gain} pts de protección para el coche del próximo año.",
            cost_usd=cost,
            atr_spent=req.atr_hours,
            cfd_spent=req.cfd_runs,
            research_gain=r_gain,
            new_part_rating=cur_rating,
            gps_required=gps_required,
        )

    if req.kind == ProjectKind.MANUFACTURE:
        # Manufacturing improves reliability & small quality polish on current spec
        polish = round(0.35 + (eng.manufacturing_efficiency / 100.0) * 0.45, 2)
        if req.target_category == "CAR":
            part_enum = PartType(req.part_name)
            new_val = min(100.0, team.car.get_part(part_enum) + polish)
            team.car.set_part(part_enum, new_val)
            ver = team.car.spec_versions.get(req.part_name, 1)
        else:
            team.power_unit.reliability = round(min(100.0, team.power_unit.reliability + polish * 1.4), 2)
            new_val = float(getattr(team.power_unit, req.part_name, team.power_unit.reliability))
            ver = 1
        return DevelopmentOutcome(
            accepted=True,
            message=f"Fabricación de lote y control de calidad completado para {req.part_name} (+{polish} afinación).",
            cost_usd=cost,
            rating_gain=polish,
            new_part_rating=round(new_val, 2),
            new_spec_version=ver,
            gps_required=1,
        )

    # DESIGN upgrade
    gain = round(base_gain, 2)
    if req.target_category == "CAR":
        part_enum = PartType(req.part_name)
        new_val = round(min(100.0, team.car.get_part(part_enum) + gain), 2)
        team.car.set_part(part_enum, new_val)
        ver = team.car.spec_versions.get(req.part_name, 1) + 1
        team.car.spec_versions[req.part_name] = ver
    else:
        cur_val = float(getattr(team.power_unit, req.part_name))
        new_val = round(min(100.0, cur_val + gain), 2)
        setattr(team.power_unit, req.part_name, new_val)
        ver = 1

    return DevelopmentOutcome(
        accepted=True,
        message=f"Nuevo diseño {req.part_name} Spec-{ver} instalado: +{gain} pts (media actual {new_val}).",
        cost_usd=cost,
        atr_spent=req.atr_hours,
        cfd_spent=req.cfd_runs,
        rating_gain=gain,
        new_part_rating=new_val,
        new_spec_version=ver,
        gps_required=gps_required,
    )

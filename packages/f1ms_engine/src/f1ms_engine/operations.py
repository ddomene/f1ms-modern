"""Between-GP operations: Pit Crew training, PU wear/penalties, Scouting, Sponsors & Season Rollover."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from f1ms_engine.models import (
    ChampionshipRules,
    DriverRaceResult,
    PartType,
    PitFocus,
    PowerUnitPart,
    QualifyingResult,
    Team,
)


@dataclass(slots=True)
class PitTrainingReport:
    team_code: str
    focus: PitFocus
    old_stop_time_s: float
    new_stop_time_s: float
    old_error_rate: float
    new_error_rate: float
    old_fatigue: float
    new_fatigue: float
    summary: str


@dataclass(slots=True)
class ScoutCandidate:
    id: str
    category: str  # DRIVER | TECHNICAL_CHIEF | HEAD_OF_AERO | SPORTING_DIRECTOR | RACE_ENGINEER
    name: str
    nationality: str
    age: int
    series: str  # F1 | F2 | F3 | FREE_AGENT
    estimated_overall: float
    true_overall: float
    potential: int
    salary_demand_usd: int
    attributes: dict[str, int] = field(default_factory=dict)
    scouted: bool = False


@dataclass(slots=True)
class SponsorSettlement:
    team_code: str
    base_payout_usd: int
    bonus_payout_usd: int
    achieved_objectives: list[str]


def train_pit_crew(team: Team, focus: PitFocus) -> PitTrainingReport:
    """Run between-GP Pit Crew training directed by the Sporting Director."""
    crew = team.pit_crew
    sd = team.sporting_director
    old_t, old_e, old_f = crew.base_stop_time_s, crew.error_rate, crew.fatigue
    crew.training_focus = focus

    sd_eff = 0.70 + (sd.training_skill / 100.0) * 0.60
    fat_mit = 1.15 - (sd.fatigue_management / 100.0) * 0.45

    if focus == PitFocus.SPEED:
        crew.base_stop_time_s = round(max(1.92, crew.base_stop_time_s - 0.065 * sd_eff), 2)
        crew.error_rate = round(min(0.14, crew.error_rate + 0.004), 4)
        crew.fatigue = round(min(100.0, crew.fatigue + 14.0 * fat_mit), 1)
        msg = "Sesión intensiva de gatos y pistolas: mejora el tiempo base pero sube la fatiga."
    elif focus == PitFocus.SAFETY:
        crew.error_rate = round(max(0.008, crew.error_rate - 0.009 * sd_eff), 4)
        crew.base_stop_time_s = round(min(3.40, crew.base_stop_time_s + 0.015), 2)
        crew.fatigue = round(min(100.0, crew.fatigue + 7.0 * fat_mit), 1)
        msg = "Protocolo de seguridad anti-errores: desciende drásticamente el riesgo de tuerca atascada."
    elif focus == PitFocus.RECOVERY:
        crew.fatigue = round(max(0.0, crew.fatigue - 24.0 * sd_eff), 1)
        msg = "Semana de descarga y fisioterapia: los mecánicos recuperan frescura antes del próximo GP."
    else:  # BALANCED
        crew.base_stop_time_s = round(max(1.98, crew.base_stop_time_s - 0.032 * sd_eff), 2)
        crew.error_rate = round(max(0.010, crew.error_rate - 0.004 * sd_eff), 4)
        crew.fatigue = round(min(100.0, crew.fatigue + 5.0 * fat_mit), 1)
        msg = "Entrenamiento equilibrado: mejora combinada en velocidad y fiabilidad con fatiga controlada."

    crew.experience = round(min(100.0, crew.experience + 0.8), 1)
    return PitTrainingReport(
        team_code=team.code,
        focus=focus,
        old_stop_time_s=old_t,
        new_stop_time_s=crew.base_stop_time_s,
        old_error_rate=old_e,
        new_error_rate=crew.error_rate,
        old_fatigue=old_f,
        new_fatigue=crew.fatigue,
        summary=msg,
    )


def apply_post_gp_wear_and_recovery(
    team: Team,
    laps_ratio: float = 1.0,
    seat_wear_factors: dict[int, float] | None = None,
) -> dict[str, float]:
    """Apply per-car Power Unit wear from a completed GP (laps & engine mode) and grow affinity."""
    pu = team.power_unit
    cooling_factor = 1.18 - (pu.cooling_package / 100.0) * 0.34
    rel_factor = 1.15 - (pu.reliability / 100.0) * 0.30
    base_rates = {
        PowerUnitPart.ICE.value: 12.5 * cooling_factor * rel_factor,
        PowerUnitPart.TURBO.value: 11.0 * cooling_factor * rel_factor,
        PowerUnitPart.ERS.value: 9.5 * rel_factor,
        PowerUnitPart.GEARBOX.value: 10.5 * rel_factor,
    }
    accum: dict[str, float] = {k: 0.0 for k in base_rates}
    for seat in (1, 2):
        raw_factor = seat_wear_factors.get(seat, laps_ratio) if seat_wear_factors is not None else laps_ratio
        factor = max(0.05, min(2.0, float(raw_factor)))
        seat_w = pu.wear_for_seat(seat)
        for comp, rate in base_rates.items():
            delta = round(rate * factor, 1)
            seat_w[comp] = round(min(100.0, seat_w.get(comp, 0.0) + delta), 1)
            accum[comp] += delta
    pu.sync_aggregate_wear()

    for eng in team.race_engineers:
        eng.driver_affinity = round(min(100.0, eng.driver_affinity + 2.2), 1)

    return {comp: round(total / 2.0, 1) for comp, total in accum.items()}


def install_new_pu_component(
    team: Team,
    component: PowerUnitPart,
    rules: ChampionshipRules,
    seat: int = 1,
) -> tuple[int, str]:
    """Install a fresh PU/Gearbox unit on a specific car seat (1 or 2), resetting only that car's wear."""
    if seat not in (1, 2):
        raise ValueError(f"Asiento inválido para instalación de UP: {seat}")
    key = component.value
    pu = team.power_unit
    seat_units = pu.units_used_for_seat(seat)
    seat_wear = pu.wear_for_seat(seat)
    seat_units[key] = seat_units.get(key, 1) + 1
    seat_wear[key] = 0.0
    pu.sync_aggregate_wear()

    quota = rules.pu_quotas.get(key, 4)
    extra = seat_units[key] - quota
    if extra <= 0:
        return (
            0,
            f"Coche #{seat}: nueva unidad de {key.upper()} instalada ({seat_units[key]}/{quota}). Sin sanción.",
        )
    penalty = rules.grid_penalty_first_extra if extra == 1 else rules.grid_penalty_next_extra
    return (
        penalty,
        f"Coche #{seat}: nueva unidad de {key.upper()} (#{seat_units[key]}, cupo {quota}): +{penalty} plazas de sanción en parrilla.",
    )


def settle_gp_sponsors(
    team: Team,
    qualifying: QualifyingResult,
    classification: list[DriverRaceResult],
) -> SponsorSettlement:
    """Compute base GP payout and objective bonuses from active sponsor contracts."""
    team_q = [e for e in qualifying.entries if e.team_code == team.code]
    team_r = [r for r in classification if r.team_code == team.code]

    base_total = 0
    bonus_total = 0
    achieved: list[str] = []

    for sp in team.sponsors:
        base_total += sp.per_gp_payout_usd
        hit = False
        if sp.objective_type == "Q3_APPEARANCE":
            hit = any(e.position <= 10 for e in team_q)
        elif sp.objective_type == "BOTH_POINTS":
            hit = len(team_r) >= 2 and all(r.points > 0 for r in team_r[:2])
        elif sp.objective_type == "PODIUM":
            hit = any(r.status == "FINISHED" and r.position <= 3 for r in team_r)
        elif sp.objective_type == "WIN":
            hit = any(r.status == "FINISHED" and r.position == 1 for r in team_r)
        elif sp.objective_type == "TOP5":
            hit = any(r.status == "FINISHED" and r.position <= 5 for r in team_r)

        if hit:
            bonus_total += sp.objective_bonus_usd
            achieved.append(f"{sp.name} ({sp.objective_type}): +${sp.objective_bonus_usd:,}")

    team.budget_usd += base_total + bonus_total
    return SponsorSettlement(
        team_code=team.code,
        base_payout_usd=base_total,
        bonus_payout_usd=bonus_total,
        achieved_objectives=achieved,
    )


_FIRST_NAMES = [
    "Lucas", "Mateo", "Oliver", "Theo", "Andrea", "Liam", "Gabriel", "Victor",
    "Enzo", "Alex", "Hugo", "Nils", "Kimi", "Rafael", "Clara", "Elena",
]
_LAST_NAMES = [
    "Vidal", "Moretti", "Lindqvist", "Kowalski", "Martins", "Crawford", "Browning",
    "Mini", "Bortoleto", "Hadjar", "Aron", "Maloney", "Bianchi", "Sato", "Richter", "Navarro",
]
_NATS = ["ESP", "GBR", "FRA", "ITA", "GER", "BRA", "NED", "AUS", "JPN", "FIN", "MEX", "USA"]


def generate_scouting_pool(seed: int, count: int = 16) -> list[ScoutCandidate]:
    """Generate a deterministic talent & technical staff scouting pool (F1/F2/F3/Free Agents)."""
    rng = random.Random(seed ^ 0x5C00_7119)
    categories = [
        ("DRIVER", "F2"),
        ("DRIVER", "F3"),
        ("DRIVER", "FREE_AGENT"),
        ("TECHNICAL_CHIEF", "FREE_AGENT"),
        ("HEAD_OF_AERO", "FREE_AGENT"),
        ("SPORTING_DIRECTOR", "FREE_AGENT"),
        ("RACE_ENGINEER", "FREE_AGENT"),
    ]
    pool: list[ScoutCandidate] = []
    for i in range(count):
        cat, series = categories[i % len(categories)]
        name = f"{rng.choice(_FIRST_NAMES)} {rng.choice(_LAST_NAMES)}"
        nat = rng.choice(_NATS)
        if cat == "DRIVER":
            age = rng.randint(18, 26) if series in ("F2", "F3") else rng.randint(23, 33)
            base = rng.randint(68, 86) if series != "F3" else rng.randint(60, 76)
            pot = min(98, base + rng.randint(4, 18))
            attrs = {
                "qua": max(55, min(97, base + rng.randint(-5, 6))),
                "pac": max(55, min(97, base + rng.randint(-5, 6))),
                "ovt": max(55, min(97, base + rng.randint(-6, 6))),
                "def_rating": max(55, min(97, base + rng.randint(-6, 6))),
                "tyr": max(55, min(97, base + rng.randint(-6, 6))),
                "wet": max(55, min(97, base + rng.randint(-7, 7))),
                "str_start": max(55, min(97, base + rng.randint(-6, 6))),
                "con": max(55, min(97, base + rng.randint(-5, 6))),
                "fbk": max(55, min(97, base + rng.randint(-6, 6))),
            }
            salary = int((base - 50) * 180_000)
        else:
            age = rng.randint(33, 56)
            base = rng.randint(70, 91)
            pot = min(96, base + rng.randint(1, 6))
            attrs = {
                "primary": base,
                "secondary": max(60, min(96, base + rng.randint(-4, 4))),
                "leadership": max(60, min(96, base + rng.randint(-5, 5))),
            }
            salary = int((base - 55) * 95_000)

        true_ovr = round(sum(attrs.values()) / len(attrs), 1)
        est_ovr = round(max(50.0, min(99.0, true_ovr + rng.uniform(-6.0, 6.0))), 1)
        pool.append(
            ScoutCandidate(
                id=f"cand-{seed}-{i + 1}",
                category=cat,
                name=name,
                nationality=nat,
                age=age,
                series=series,
                estimated_overall=est_ovr,
                true_overall=true_ovr,
                potential=pot,
                salary_demand_usd=max(650_000, salary),
                attributes=attrs,
                scouted=False,
            )
        )
    return pool


def rollover_season(
    teams: list[Team],
    wcc_order: list[str],
    regulation_change_severity: float = 0.15,  # 0.08 minor, 0.25 major reset
    rules: ChampionshipRules | None = None,
) -> dict[str, dict]:
    """Execute Season Rerater + Regulation Change + WCC Prize Money + ATR Reset."""
    from f1ms_engine.r_and_d import compute_atr_allocation

    active_rules = rules or ChampionshipRules()
    report: dict[str, dict] = {}
    rank_map = {code: idx for idx, code in enumerate(wcc_order, start=1)}
    total_teams = max(1, len(teams))

    for team in teams:
        pos = rank_map.get(team.code, total_teams)
        # WCC prize money: $60M for 1st down to $22M for last
        prize_usd = int(60_000_000 - ((pos - 1) / max(1, total_teams - 1)) * 38_000_000)
        team.budget_usd += prize_usd
        team.cost_cap_spent_usd = 0

        # Reset ATR sliding scale
        atr_h, cfd_r = compute_atr_allocation(pos, total_teams, active_rules.base_atr_hours)
        team.engineering.atr_hours_remaining = atr_h
        team.engineering.cfd_runs_remaining = cfd_r

        # Apply regulation change cushioned by next-season Research
        car_changes: dict[str, float] = {}
        for part in PartType:
            cur = team.car.get_part(part)
            reg_drop = cur * regulation_change_severity
            research_shield = team.car.next_season_research.get(part.value, 0.0)
            new_val = round(max(45.0, min(98.0, cur - reg_drop + research_shield)), 2)
            team.car.set_part(part, new_val)
            team.car.next_season_research[part.value] = 0.0
            team.car.spec_versions[part.value] = 1
            car_changes[part.value] = round(new_val - cur, 2)

        # Reset per-car PU wear & quotas + slight PU reg change (including customer PU sub-packages)
        for pu_part in PowerUnitPart:
            team.power_unit.wear[pu_part.value] = 0.0
            team.power_unit.units_used[pu_part.value] = 1
            for seat in (1, 2):
                team.power_unit.wear_for_seat(seat)[pu_part.value] = 0.0
                team.power_unit.units_used_for_seat(seat)[pu_part.value] = 1
            cur_pu = team.power_unit.get_part(pu_part)
            pu_shield = team.power_unit.next_season_research.get(pu_part.value, 0.0)
            new_pu = round(max(50.0, min(98.0, cur_pu - cur_pu * (regulation_change_severity * 0.45) + pu_shield)), 2)
            team.power_unit.set_part(pu_part, new_pu)
            team.power_unit.next_season_research[pu_part.value] = 0.0
        for aux_pkg in ("cooling_package", "ers_mapping", "reliability"):
            cur_aux = float(getattr(team.power_unit, aux_pkg))
            aux_shield = team.power_unit.next_season_research.get(aux_pkg, 0.0)
            if aux_shield > 0.0 or regulation_change_severity > 0.0:
                new_aux = round(
                    max(50.0, min(98.0, cur_aux - cur_aux * (regulation_change_severity * 0.25) + aux_shield)),
                    2,
                )
                setattr(team.power_unit, aux_pkg, new_aux)
            team.power_unit.next_season_research[aux_pkg] = 0.0

        # Driver Rerater (age curve: <=25 grows towards potential, >=34 gradual decline)
        driver_changes: list[dict] = []
        for drv in team.drivers:
            old_ovr = drv.overall
            drv.age += 1
            drv.contract_years = max(0, drv.contract_years - 1)
            drv.fatigue = 0.0
            if drv.age <= 25:
                delta = 2 if drv.overall < drv.potential else 1
            elif drv.age <= 32:
                delta = 1 if drv.morale >= 80 else 0
            else:
                delta = -2 if drv.age >= 37 else -1

            for attr in ("qua", "pac", "ovt", "def_rating", "tyr", "wet", "str_start", "con", "fbk"):
                cur_a = int(getattr(drv, attr))
                setattr(drv, attr, max(45, min(99, cur_a + delta)))
            driver_changes.append({"driver": drv.code, "age": drv.age, "delta_ovr": round(drv.overall - old_ovr, 1)})

        # Clear any undelivered old-regulation upgrades and refresh pit crew fatigue
        team.pending_upgrades.clear()
        team.pit_crew.fatigue = 10.0
        team.pit_crew.last_trained_round_count = -1

        report[team.code] = {
            "wcc_position": pos,
            "prize_usd": prize_usd,
            "new_atr_hours": atr_h,
            "new_cfd_runs": cfd_r,
            "car_deltas": car_changes,
            "driver_changes": driver_changes,
        }

    return report

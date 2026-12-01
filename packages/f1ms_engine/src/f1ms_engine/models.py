"""Core domain models for the deterministic F1MS Modern simulation engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Compound(StrEnum):
    SOFT = "Soft"
    MEDIUM = "Medium"
    HARD = "Hard"
    INTER = "Inter"
    WET = "Wet"


class Weather(StrEnum):
    DRY = "DRY"
    DAMP = "DAMP"
    WET = "WET"
    MONSOON = "MONSOON"


class PaceMode(StrEnum):
    CONSERVE = "Conserve"
    STANDARD = "Standard"
    PUSH = "Push"
    ATTACK = "Attack"


class ErsMode(StrEnum):
    HARVEST = "Harvest"
    NEUTRAL = "Neutral"
    OVERTAKE = "Overtake"
    DEPLOY = "Deploy"


class EngineMode(StrEnum):
    SAFE = "Safe"
    STANDARD = "Standard"
    PUSH = "Push"


class EraPreset(StrEnum):
    F1_2024_2026 = "F1_2024_2026"
    F1_2010S = "F1_2010s"
    F1_2000S = "F1_2000s"
    F1_1990S = "F1_1990s"


class PartType(StrEnum):
    FRONT_WING = "front_wing"
    REAR_WING = "rear_wing"
    FLOOR = "floor"
    SIDEPODS = "sidepods"
    CHASSIS = "chassis"
    SUSPENSION = "suspension"


class PowerUnitPart(StrEnum):
    ICE = "ice"
    TURBO = "turbo"
    ERS = "ers"
    GEARBOX = "gearbox"


class PitFocus(StrEnum):
    SPEED = "SPEED"
    SAFETY = "SAFETY"
    BALANCED = "BALANCED"
    RECOVERY = "RECOVERY"


class ProjectKind(StrEnum):
    DESIGN = "DESIGN"
    MANUFACTURE = "MANUFACTURE"
    RESEARCH = "RESEARCH"


class StaffRole(StrEnum):
    TECHNICAL_CHIEF = "TECHNICAL_CHIEF"
    HEAD_OF_AERO = "HEAD_OF_AERO"
    SPORTING_DIRECTOR = "SPORTING_DIRECTOR"
    RACE_ENGINEER = "RACE_ENGINEER"


class CommentaryDensity(StrEnum):
    BALANCED = "BALANCED"
    EXHAUSTIVE = "EXHAUSTIVE"


AERO_PARTS: frozenset[PartType] = frozenset(
    {PartType.FRONT_WING, PartType.REAR_WING, PartType.FLOOR, PartType.SIDEPODS}
)
MECHANICAL_PARTS: frozenset[PartType] = frozenset({PartType.CHASSIS, PartType.SUSPENSION})
DRY_COMPOUNDS: frozenset[Compound] = frozenset({Compound.SOFT, Compound.MEDIUM, Compound.HARD})
WET_COMPOUNDS: frozenset[Compound] = frozenset({Compound.INTER, Compound.WET})


@dataclass(slots=True)
class ChampionshipRules:
    era: EraPreset = EraPreset.F1_2024_2026
    race_points: list[int] = field(default_factory=lambda: [25, 18, 15, 12, 10, 8, 6, 4, 2, 1])
    sprint_points: list[int] = field(default_factory=lambda: [8, 7, 6, 5, 4, 3, 2, 1])
    fastest_lap_point: bool = True
    fastest_lap_top_n: int = 10
    require_two_dry_compounds: bool = True
    drs_enabled: bool = True
    refueling_enabled: bool = False
    pu_quotas: dict[str, int] = field(
        default_factory=lambda: {"ice": 4, "turbo": 4, "ers": 3, "gearbox": 4}
    )
    grid_penalty_first_extra: int = 10
    grid_penalty_next_extra: int = 5
    cost_cap_usd: int = 135_000_000
    base_atr_hours: float = 100.0
    reliability_failure_scale: float = 1.0

    @classmethod
    def for_era(cls, era: EraPreset) -> ChampionshipRules:
        if era == EraPreset.F1_2010S:
            return cls(
                era=era,
                race_points=[25, 18, 15, 12, 10, 8, 6, 4, 2, 1],
                sprint_points=[],
                fastest_lap_point=False,
                require_two_dry_compounds=True,
                drs_enabled=True,
                refueling_enabled=False,
                pu_quotas={"ice": 4, "turbo": 4, "ers": 4, "gearbox": 5},
                reliability_failure_scale=1.15,
            )
        if era == EraPreset.F1_2000S:
            return cls(
                era=era,
                race_points=[10, 8, 6, 5, 4, 3, 2, 1],
                sprint_points=[],
                fastest_lap_point=False,
                require_two_dry_compounds=False,
                drs_enabled=False,
                refueling_enabled=True,
                pu_quotas={"ice": 10, "turbo": 10, "ers": 10, "gearbox": 10},
                reliability_failure_scale=1.45,
            )
        if era == EraPreset.F1_1990S:
            return cls(
                era=era,
                race_points=[10, 6, 4, 3, 2, 1],
                sprint_points=[],
                fastest_lap_point=False,
                require_two_dry_compounds=False,
                drs_enabled=False,
                refueling_enabled=True,
                pu_quotas={"ice": 16, "turbo": 16, "ers": 16, "gearbox": 16},
                reliability_failure_scale=1.9,
            )
        return cls(era=EraPreset.F1_2024_2026)


@dataclass(slots=True)
class CarSetup:
    front_wing_angle: int = 50
    rear_wing_angle: int = 50
    camber_stability: int = 50
    suspension_height: int = 50
    differential_brakes: int = 50

    def clamped(self) -> CarSetup:
        return CarSetup(
            front_wing_angle=max(0, min(100, int(self.front_wing_angle))),
            rear_wing_angle=max(0, min(100, int(self.rear_wing_angle))),
            camber_stability=max(0, min(100, int(self.camber_stability))),
            suspension_height=max(0, min(100, int(self.suspension_height))),
            differential_brakes=max(0, min(100, int(self.differential_brakes))),
        )

    def as_dict(self) -> dict[str, int]:
        return {
            "front_wing_angle": self.front_wing_angle,
            "rear_wing_angle": self.rear_wing_angle,
            "camber_stability": self.camber_stability,
            "suspension_height": self.suspension_height,
            "differential_brakes": self.differential_brakes,
        }


@dataclass(slots=True)
class Driver:
    id: str
    code: str
    name: str
    number: int
    nationality: str = "ESP"
    age: int = 25
    potential: int = 85
    seat: int = 1  # 1, 2, or 0 for reserve
    qua: int = 80
    pac: int = 80
    ovt: int = 78
    def_rating: int = 78
    tyr: int = 78
    wet: int = 78
    str_start: int = 78
    con: int = 80
    fbk: int = 78
    morale: int = 75
    fatigue: float = 0.0
    salary_usd: int = 5_000_000
    contract_years: int = 2

    @property
    def overall(self) -> float:
        return round(
            0.16 * self.qua
            + 0.20 * self.pac
            + 0.12 * self.ovt
            + 0.10 * self.def_rating
            + 0.12 * self.tyr
            + 0.08 * self.wet
            + 0.08 * self.str_start
            + 0.09 * self.con
            + 0.05 * self.fbk,
            1,
        )


@dataclass(slots=True)
class TechnicalChief:
    name: str
    age: int = 48
    chassis_skill: int = 78
    suspension_skill: int = 78
    integration_skill: int = 78
    reliability_skill: int = 78
    leadership: int = 78
    salary_usd: int = 3_200_000
    contract_years: int = 3

    @property
    def overall(self) -> float:
        return round(
            (
                self.chassis_skill
                + self.suspension_skill
                + self.integration_skill
                + self.reliability_skill
                + self.leadership
            )
            / 5.0,
            1,
        )


@dataclass(slots=True)
class HeadOfAero:
    name: str
    age: int = 45
    high_speed_aero: int = 78
    low_speed_aero: int = 78
    drs_efficiency: int = 78
    dirty_air_control: int = 76
    quality_control: int = 78
    salary_usd: int = 2_800_000
    contract_years: int = 3

    @property
    def overall(self) -> float:
        return round(
            (
                self.high_speed_aero
                + self.low_speed_aero
                + self.drs_efficiency
                + self.dirty_air_control
                + self.quality_control
            )
            / 5.0,
            1,
        )


@dataclass(slots=True)
class SportingDirector:
    name: str
    age: int = 50
    pit_ops: int = 78
    strategy_rules: int = 78
    training_skill: int = 78
    fatigue_management: int = 76
    salary_usd: int = 2_200_000
    contract_years: int = 3

    @property
    def overall(self) -> float:
        return round(
            (
                self.pit_ops
                + self.strategy_rules
                + self.training_skill
                + self.fatigue_management
            )
            / 4.0,
            1,
        )


@dataclass(slots=True)
class RaceEngineer:
    name: str
    assigned_seat: int  # 1 or 2
    age: int = 38
    setup_feedback: int = 78
    communication: int = 78
    race_management: int = 78
    driver_affinity: float = 65.0
    salary_usd: int = 1_100_000
    contract_years: int = 2

    @property
    def overall(self) -> float:
        return round(
            (self.setup_feedback + self.communication + self.race_management) / 3.0, 1
        )


@dataclass(slots=True)
class EngineeringDept:
    engineers_count: int = 20
    design_speed: int = 75
    manufacturing_efficiency: int = 75
    factory_level: int = 3
    atr_hours_remaining: float = 100.0
    cfd_runs_remaining: int = 40


@dataclass(slots=True)
class ScoutingDept:
    scouts_count: int = 4
    reach: int = 75
    report_speed: int = 75
    accuracy: int = 76
    negotiation: int = 75


@dataclass(slots=True)
class PitCrew:
    base_stop_time_s: float = 2.65
    error_rate: float = 0.045
    fatigue: float = 15.0
    training_focus: PitFocus = PitFocus.BALANCED
    experience: float = 75.0
    last_trained_round_count: int = -1


@dataclass(slots=True)
class CarSpec:
    front_wing: float = 75.0
    rear_wing: float = 75.0
    floor: float = 75.0
    sidepods: float = 75.0
    chassis: float = 75.0
    suspension: float = 75.0
    spec_versions: dict[str, int] = field(
        default_factory=lambda: {p.value: 1 for p in PartType}
    )
    next_season_research: dict[str, float] = field(
        default_factory=lambda: {p.value: 0.0 for p in PartType}
    )

    def get_part(self, part: PartType) -> float:
        return float(getattr(self, part.value))

    def set_part(self, part: PartType, value: float) -> None:
        setattr(self, part.value, round(max(20.0, min(100.0, value)), 2))

    @property
    def overall(self) -> float:
        return round(
            0.16 * self.front_wing
            + 0.16 * self.rear_wing
            + 0.24 * self.floor
            + 0.12 * self.sidepods
            + 0.16 * self.chassis
            + 0.16 * self.suspension,
            1,
        )


@dataclass(slots=True)
class PowerUnitSpec:
    supplier_name: str = "F1MS Works"
    is_works_manufacturer: bool = True
    ice: float = 78.0
    turbo: float = 78.0
    ers: float = 78.0
    gearbox: float = 78.0
    reliability: float = 82.0
    cooling_package: float = 76.0
    ers_mapping: float = 76.0
    wear: dict[str, float] = field(
        default_factory=lambda: {"ice": 0.0, "turbo": 0.0, "ers": 0.0, "gearbox": 0.0}
    )
    units_used: dict[str, int] = field(
        default_factory=lambda: {"ice": 1, "turbo": 1, "ers": 1, "gearbox": 1}
    )
    car_wear: dict[str, dict[str, float]] = field(
        default_factory=lambda: {
            "1": {"ice": 0.0, "turbo": 0.0, "ers": 0.0, "gearbox": 0.0},
            "2": {"ice": 0.0, "turbo": 0.0, "ers": 0.0, "gearbox": 0.0},
        }
    )
    car_units_used: dict[str, dict[str, int]] = field(
        default_factory=lambda: {
            "1": {"ice": 1, "turbo": 1, "ers": 1, "gearbox": 1},
            "2": {"ice": 1, "turbo": 1, "ers": 1, "gearbox": 1},
        }
    )
    next_season_research: dict[str, float] = field(
        default_factory=lambda: {p.value: 0.0 for p in PowerUnitPart}
    )

    def get_part(self, part: PowerUnitPart) -> float:
        return float(getattr(self, part.value))

    def set_part(self, part: PowerUnitPart, value: float) -> None:
        setattr(self, part.value, round(max(20.0, min(100.0, value)), 2))

    def wear_for_seat(self, seat: int) -> dict[str, float]:
        key = str(seat)
        if key not in self.car_wear or not self.car_wear[key]:
            self.car_wear[key] = dict(self.wear)
        return self.car_wear[key]

    def units_used_for_seat(self, seat: int) -> dict[str, int]:
        key = str(seat)
        if key not in self.car_units_used or not self.car_units_used[key]:
            self.car_units_used[key] = dict(self.units_used)
        return self.car_units_used[key]

    def sync_aggregate_wear(self) -> None:
        w1 = self.wear_for_seat(1)
        w2 = self.wear_for_seat(2)
        u1 = self.units_used_for_seat(1)
        u2 = self.units_used_for_seat(2)
        for comp in ("ice", "turbo", "ers", "gearbox"):
            self.wear[comp] = round((w1.get(comp, 0.0) + w2.get(comp, 0.0)) / 2.0, 1)
            self.units_used[comp] = max(u1.get(comp, 1), u2.get(comp, 1))

    def effective_power_for_seat(self, seat: int) -> float:
        base = 0.36 * self.ice + 0.22 * self.turbo + 0.24 * self.ers + 0.18 * self.gearbox
        mapping_bonus = (self.ers_mapping - 75.0) * 0.12
        seat_w = self.wear_for_seat(seat)
        avg_wear = sum(seat_w.values()) / max(1, len(seat_w))
        wear_penalty = max(0.0, (avg_wear - 35.0) * 0.18)
        return round(max(30.0, base + mapping_bonus - wear_penalty), 2)

    @property
    def effective_power(self) -> float:
        return round((self.effective_power_for_seat(1) + self.effective_power_for_seat(2)) / 2.0, 2)


@dataclass(slots=True)
class SponsorContract:
    name: str
    per_gp_payout_usd: int
    objective_type: str  # "Q3_APPEARANCE" | "BOTH_POINTS" | "PODIUM" | "WIN" | "TOP5"
    objective_bonus_usd: int


@dataclass(slots=True)
class PendingUpgrade:
    id: str
    target_category: str  # "CAR" | "POWER_UNIT"
    part_name: str
    kind: str  # "DESIGN" | "MANUFACTURE"
    rating_gain: float
    new_spec_version: int
    gps_remaining: int
    summary: str = ""


@dataclass(slots=True)
class Team:
    id: str
    code: str
    name: str
    primary_color: str = "#e10600"
    secondary_color: str = "#ffffff"
    budget_usd: int = 45_000_000
    cost_cap_spent_usd: int = 0
    drivers: list[Driver] = field(default_factory=list)
    technical_chief: TechnicalChief = field(default_factory=lambda: TechnicalChief("A. Technical"))
    head_of_aero: HeadOfAero = field(default_factory=lambda: HeadOfAero("B. Aero"))
    sporting_director: SportingDirector = field(default_factory=lambda: SportingDirector("C. Sporting"))
    race_engineers: list[RaceEngineer] = field(
        default_factory=lambda: [
            RaceEngineer("Ing. Carrera #1", assigned_seat=1),
            RaceEngineer("Ing. Carrera #2", assigned_seat=2),
        ]
    )
    engineering: EngineeringDept = field(default_factory=EngineeringDept)
    scouting: ScoutingDept = field(default_factory=ScoutingDept)
    pit_crew: PitCrew = field(default_factory=PitCrew)
    car: CarSpec = field(default_factory=CarSpec)
    power_unit: PowerUnitSpec = field(default_factory=PowerUnitSpec)
    sponsors: list[SponsorContract] = field(default_factory=list)
    pending_upgrades: list[PendingUpgrade] = field(default_factory=list)

    def race_drivers(self) -> list[Driver]:
        return sorted([d for d in self.drivers if d.seat in (1, 2)], key=lambda d: d.seat)

    def engineer_for_seat(self, seat: int) -> RaceEngineer:
        for eng in self.race_engineers:
            if eng.assigned_seat == seat:
                return eng
        return self.race_engineers[0]


@dataclass(slots=True)
class Circuit:
    id: str
    slug: str
    name: str
    country: str
    laps: int
    lap_length_km: float
    base_lap_time_s: float
    pit_lane_loss_s: float
    high_speed_weight: float
    medium_speed_weight: float
    low_speed_weight: float
    power_weight: float
    tyre_abrasion: float  # 0.6 - 1.5
    overtaking_difficulty: float  # 0.2 (easy) - 0.95 (Monaco)
    rain_probability: float  # 0.0 - 0.8
    sc_probability: float  # 0.1 - 0.85
    drs_zones: int
    ideal_setup: CarSetup = field(default_factory=CarSetup)
    svg_points: list[tuple[float, float]] = field(default_factory=list)
    fia_grade: str = "Grade 1"
    category: str = "F1_CURRENT"  # F1_CURRENT | F1_2000_2025 | GRADE_1_NON_F1 | OVAL_NA
    f1_years: str = ""
    sector_landmarks: tuple[str, str, str] = (
        "el primer sector",
        "el segundo sector",
        "el tramo final del trazado",
    )


@dataclass(slots=True)
class CarPlan:
    seat: int
    driver_code: str
    start_compound: Compound = Compound.MEDIUM
    pace: PaceMode = PaceMode.STANDARD
    ers: ErsMode = ErsMode.NEUTRAL
    engine: EngineMode = EngineMode.STANDARD
    fuel_load_kg: float = 105.0
    setup: CarSetup = field(default_factory=CarSetup)


@dataclass(slots=True)
class TeamStrategySheet:
    team_code: str
    car_plans: dict[int, CarPlan] = field(default_factory=dict)
    raw_orders: list[str] = field(default_factory=list)
    raw_text: str = ""
    grid_penalties: dict[int, int] = field(default_factory=dict)  # seat -> extra grid places


@dataclass(slots=True)
class ParameterFeedback:
    parameter: str
    current_value: int
    status: str  # OPTIMAL | CLOSE | ADJUSTABLE | OFF
    suggested_min: int
    suggested_max: int
    engineer_note: str


@dataclass(slots=True)
class PracticeDriverReport:
    driver_code: str
    driver_name: str
    team_code: str
    seat: int
    engineer_name: str
    affinity: float
    setup_confidence: float  # 0..100
    best_lap_s: float
    laps_completed: int
    parameters: list[ParameterFeedback]
    radio_summary: str


@dataclass(slots=True)
class QualifyingEntry:
    position: int
    grid_position: int
    grid_penalty: int
    driver_code: str
    driver_name: str
    team_code: str
    team_color: str
    q1_time_s: float | None
    q2_time_s: float | None
    q3_time_s: float | None
    best_time_s: float
    sector1_s: float
    sector2_s: float
    sector3_s: float
    compound: Compound
    eliminated_in: str | None = None


@dataclass(slots=True)
class QualifyingResult:
    session_name: str
    weather: Weather
    entries: list[QualifyingEntry]
    commentary: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PitStopRecord:
    lap: int
    driver_code: str
    team_code: str
    from_compound: Compound
    to_compound: Compound
    stationary_time_s: float
    total_loss_s: float
    error_occurred: bool
    error_reason: str | None = None
    fuel_added_kg: float = 0.0


@dataclass(slots=True)
class RaceEvent:
    lap: int
    sector: int
    event_type: str  # START | OVERTAKE | PIT | AST_ORDER | WEATHER | SC | VSC | RED_FLAG | DNF | PENALTY | FASTEST_LAP | FINISH
    driver_code: str | None
    team_code: str | None
    message: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class LapCarFrame:
    driver_code: str
    team_code: str
    team_color: str
    position: int
    lap: int
    total_time_s: float
    gap_to_leader_s: float
    interval_s: float
    last_lap_s: float
    sector1_s: float
    sector2_s: float
    sector3_s: float
    compound: str
    tyre_wear: float
    tyre_age: int
    ers_pct: float
    fuel_kg: float
    pits: int
    track_progress: float  # 0.0..1.0 for 2D SVG map
    status: str  # RUNNING | PIT | DNF


@dataclass(slots=True)
class LapSnapshot:
    lap: int
    weather: str
    track_wetness: float
    flag: str  # GREEN | VSC | SC | RED
    cars: list[LapCarFrame]


@dataclass(slots=True)
class DriverRaceResult:
    position: int
    grid_position: int
    positions_gained: int
    driver_code: str
    driver_name: str
    team_code: str
    team_name: str
    team_color: str
    laps_completed: int
    total_time_s: float
    gap_to_leader_s: float
    best_lap_s: float
    points: int
    fastest_lap: bool
    pits: int
    compounds_used: list[str]
    penalty_seconds: int
    status: str  # FINISHED | DNF | DSQ
    dnf_reason: str | None = None
    rating: float = 7.0
    overtakes_made: int = 0
    laps_down: int = 0
    stints: list[dict[str, Any]] = field(default_factory=list)


@dataclass(slots=True)
class GrandPrixResult:
    seed: int
    circuit_slug: str
    circuit_name: str
    is_sprint_weekend: bool
    weather_summary: str
    practice: list[PracticeDriverReport]
    qualifying: QualifyingResult
    sprint: list[DriverRaceResult] | None
    race_classification: list[DriverRaceResult]
    fastest_lap_driver: str | None
    fastest_lap_time_s: float | None
    driver_of_the_day: str | None
    pit_stops: list[PitStopRecord]
    events: list[RaceEvent]
    lap_snapshots: list[LapSnapshot]
    editorial_chronicle: dict[str, Any]
    txt_report: str

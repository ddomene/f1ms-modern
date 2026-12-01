"""Tyre degradation, compound grip curves, track evolution, and dynamic weather physics."""

from __future__ import annotations

import random
from dataclasses import dataclass

from f1ms_engine.models import Compound, PaceMode, Weather


@dataclass(frozen=True, slots=True)
class TyrePhysics:
    compound: Compound
    base_delta_s: float  # negative is faster
    wear_per_lap_base: float  # percentage points per lap on abrasion=1.0
    cliff_wear_pct: float  # wear threshold after which lap time drops sharply
    cliff_penalty_per_pct: float  # seconds lost per % above cliff
    warmup_laps: int


TYRE_SPECS: dict[Compound, TyrePhysics] = {
    Compound.SOFT: TyrePhysics(Compound.SOFT, -0.78, 4.35, 68.0, 0.095, 0),
    Compound.MEDIUM: TyrePhysics(Compound.MEDIUM, -0.28, 2.85, 74.0, 0.075, 1),
    Compound.HARD: TyrePhysics(Compound.HARD, 0.22, 1.85, 80.0, 0.060, 2),
    Compound.INTER: TyrePhysics(Compound.INTER, 1.80, 2.60, 72.0, 0.080, 1),
    Compound.WET: TyrePhysics(Compound.WET, 3.60, 2.00, 78.0, 0.065, 1),
}

PACE_WEAR_MULT: dict[PaceMode, float] = {
    PaceMode.CONSERVE: 0.78,
    PaceMode.STANDARD: 1.00,
    PaceMode.PUSH: 1.24,
    PaceMode.ATTACK: 1.48,
}

PACE_TIME_DELTA: dict[PaceMode, float] = {
    PaceMode.CONSERVE: 0.42,
    PaceMode.STANDARD: 0.00,
    PaceMode.PUSH: -0.26,
    PaceMode.ATTACK: -0.46,
}


def tyre_lap_time_delta(
    compound: Compound,
    wear_pct: float,
    tyre_age: int,
    weather: Weather,
    track_wetness: float,
) -> float:
    """Compute lap time delta (seconds) from compound grip, wear, cliff, and weather match."""
    spec = TYRE_SPECS[compound]
    delta = spec.base_delta_s

    # Warm-up penalty on very first lap out of pits for harder compounds
    if tyre_age == 0 and spec.warmup_laps > 0:
        delta += 0.25 * spec.warmup_laps

    # Linear degradation + cliff
    delta += (wear_pct / 100.0) * 1.65
    if wear_pct > spec.cliff_wear_pct:
        delta += (wear_pct - spec.cliff_wear_pct) * spec.cliff_penalty_per_pct

    # Weather / compound match physics
    if compound in (Compound.SOFT, Compound.MEDIUM, Compound.HARD):
        if weather == Weather.DAMP or 0.18 <= track_wetness < 0.42:
            delta += 1.6 + track_wetness * 4.0
        elif weather == Weather.WET or 0.42 <= track_wetness < 0.78:
            delta += 6.5 + track_wetness * 8.0
        elif weather == Weather.MONSOON or track_wetness >= 0.78:
            delta += 14.0
    elif compound == Compound.INTER:
        if track_wetness < 0.14:
            delta += 3.4  # overheating on dry track
        elif track_wetness > 0.78:
            delta += 4.2  # aquaplaning in monsoon
        else:
            delta -= 0.4  # sweet spot
    elif compound == Compound.WET:
        if track_wetness < 0.25:
            delta += 6.5
        elif track_wetness < 0.55:
            delta += 2.6
        else:
            delta -= 0.9

    return delta


def compute_lap_tyre_wear(
    compound: Compound,
    circuit_abrasion: float,
    pace: PaceMode,
    driver_tyr_skill: int,
    suspension_rating: float,
    track_wetness: float,
    under_sc: bool,
) -> float:
    """Compute percentage points of tyre wear added during a single lap."""
    spec = TYRE_SPECS[compound]
    wear = spec.wear_per_lap_base * circuit_abrasion * PACE_WEAR_MULT[pace]
    # Better driver tyre management and suspension lower wear
    driver_factor = 1.18 - (driver_tyr_skill / 100.0) * 0.34
    susp_factor = 1.12 - (suspension_rating / 100.0) * 0.22
    wear *= driver_factor * susp_factor

    # Wrong tyre on dry track shreds inters/wets rapidly
    if compound in (Compound.INTER, Compound.WET) and track_wetness < 0.15:
        wear *= 1.85
    if under_sc:
        wear *= 0.35
    return max(0.35, wear)


def generate_weather_timeline(
    total_laps: int,
    rain_probability: float,
    rng: random.Random,
) -> list[tuple[Weather, float]]:
    """Generate a deterministic lap-by-lap weather and track wetness (0..1) timeline."""
    will_rain = rng.random() < rain_probability
    if not will_rain:
        return [(Weather.DRY, 0.0) for _ in range(total_laps + 1)]

    # Rain window starts at a realistic point in the GP and evolves smoothly
    start_lap = rng.randint(1, max(1, int(total_laps * 0.72)))
    duration = rng.randint(max(5, total_laps // 6), max(8, int(total_laps * 0.55)))
    end_lap = min(total_laps, start_lap + duration)
    peak_intensity = rng.uniform(0.45, 0.95)

    wetness = 0.35 if start_lap == 1 else 0.0
    timeline: list[tuple[Weather, float]] = []
    for lap in range(total_laps + 1):
        if start_lap <= lap <= end_lap:
            mid = (start_lap + end_lap) / 2.0
            dist = abs(lap - mid) / max(1.0, (end_lap - start_lap) / 2.0)
            target = peak_intensity * (1.0 - 0.35 * dist)
            wetness = min(1.0, wetness + (target - wetness) * 0.38 + rng.uniform(-0.03, 0.04))
        else:
            wetness = max(0.0, wetness - 0.085)

        if wetness < 0.15:
            w = Weather.DRY
        elif wetness < 0.40:
            w = Weather.DAMP
        elif wetness < 0.78:
            w = Weather.WET
        else:
            w = Weather.MONSOON
        timeline.append((w, round(wetness, 3)))
    return timeline


def optimal_compound_for_weather(weather: Weather, track_wetness: float) -> Compound:
    if weather == Weather.MONSOON or track_wetness >= 0.76:
        return Compound.WET
    if weather in (Weather.WET, Weather.DAMP) or track_wetness >= 0.25:
        return Compound.INTER
    return Compound.MEDIUM

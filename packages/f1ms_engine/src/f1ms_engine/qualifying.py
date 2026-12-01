"""Q1 / Q2 / Q3 (and Sprint Shootout) qualifying simulator with sectors and grid penalties."""

from __future__ import annotations

import random

from f1ms_engine.models import (
    ChampionshipRules,
    Circuit,
    Compound,
    Driver,
    QualifyingEntry,
    QualifyingResult,
    Team,
    TeamStrategySheet,
    Weather,
)


def _car_circuit_score(team: Team, circuit: Circuit, seat: int | None = None) -> float:
    """Weighted car + power unit score on this specific circuit (0..100 scale)."""
    car = team.car
    pu = team.power_unit
    aero_hi = 0.40 * car.floor + 0.35 * car.rear_wing + 0.25 * car.sidepods
    aero_mid = 0.45 * car.floor + 0.30 * car.front_wing + 0.25 * car.chassis
    aero_low = 0.40 * car.front_wing + 0.35 * car.suspension + 0.25 * car.chassis
    power_score = pu.effective_power_for_seat(seat) if seat in (1, 2) else pu.effective_power

    total_w = (
        circuit.high_speed_weight
        + circuit.medium_speed_weight
        + circuit.low_speed_weight
        + circuit.power_weight
    )
    if total_w <= 0:
        return (car.overall + power_score) / 2.0

    return (
        circuit.high_speed_weight * aero_hi
        + circuit.medium_speed_weight * aero_mid
        + circuit.low_speed_weight * aero_low
        + circuit.power_weight * power_score
    ) / total_w


def _simulate_hotlap(
    team: Team,
    driver: Driver,
    circuit: Circuit,
    setup_confidence: float,
    weather: Weather,
    track_evolution_s: float,
    rng: random.Random,
) -> tuple[float, float, float, float, Compound]:
    car_score = _car_circuit_score(team, circuit, seat=driver.seat)
    driver_score = 0.65 * driver.qua + 0.20 * driver.con + 0.15 * (
        driver.wet if weather != Weather.DRY else driver.pac
    )
    # Scale second deltas proportionally to circuit lap duration so 16-45s ovals stay realistic
    lap_time_scale = max(0.32, min(1.25, circuit.base_lap_time_s / 85.0))
    # 10 rating points ~ 0.62s for car and 0.34s for driver on a ~85s road course
    car_delta = (82.0 - car_score) * 0.062 * lap_time_scale
    drv_delta = (82.0 - driver_score) * 0.034 * lap_time_scale
    setup_delta = (100.0 - setup_confidence) * 0.009 * lap_time_scale

    if weather == Weather.MONSOON:
        weather_delta, compound = 8.4 * lap_time_scale, Compound.WET
    elif weather == Weather.WET:
        weather_delta, compound = 5.2 * lap_time_scale, Compound.INTER
    elif weather == Weather.DAMP:
        weather_delta, compound = 2.6 * lap_time_scale, Compound.INTER
    else:
        weather_delta, compound = -0.85 * lap_time_scale, Compound.SOFT

    # Consistency governs mistake variance on flying lap
    sigma = max(0.06, 0.28 - (driver.con / 100.0) * 0.19) * lap_time_scale
    mistake = rng.gauss(0.0, sigma)
    traffic = (rng.uniform(0.0, 0.35) if rng.random() < 0.12 else 0.0) * lap_time_scale

    lap_time = (
        circuit.base_lap_time_s
        + car_delta
        + drv_delta
        + setup_delta
        + weather_delta
        - track_evolution_s * lap_time_scale
        + mistake
        + traffic
    )
    lap_time = round(max(circuit.base_lap_time_s * 0.88, lap_time), 3)

    # Split into 3 realistic sectors summing exactly to lap_time
    s1 = round(lap_time * rng.uniform(0.30, 0.34), 3)
    s2 = round(lap_time * rng.uniform(0.34, 0.38), 3)
    s3 = round(lap_time - s1 - s2, 3)
    return lap_time, s1, s2, s3, compound


def simulate_qualifying(
    teams: list[Team],
    circuit: Circuit,
    rules: ChampionshipRules,
    setup_confidences: dict[str, float],
    strategies: dict[str, TeamStrategySheet],
    seed: int,
    session_name: str = "Qualifying",
    force_weather: Weather | None = None,
) -> QualifyingResult:
    """Simulate Q1 -> Q2 -> Q3 elimination knockout qualifying and compute starting grid."""
    rng = random.Random(seed ^ 0x51A1_1F1E)
    if force_weather is not None:
        weather = force_weather
    else:
        r = rng.random()
        if r < circuit.rain_probability * 0.35:
            weather = Weather.WET
        elif r < circuit.rain_probability * 0.70:
            weather = Weather.DAMP
        else:
            weather = Weather.DRY

    roster: list[tuple[Team, Driver, int]] = []
    for team in teams:
        sheet = strategies.get(team.code)
        for drv in team.race_drivers():
            pen = sheet.grid_penalties.get(drv.seat, 0) if sheet else 0
            roster.append((team, drv, pen))

    total = len(roster)
    q2_cut = max(2, min(15, round(total * 0.75))) if total > 6 else total
    q3_cut = max(2, min(10, round(total * 0.50))) if total > 4 else total

    records: dict[str, dict] = {}
    for team, drv, pen in roster:
        conf = setup_confidences.get(drv.code, 75.0)
        t1, s1, s2, s3, comp = _simulate_hotlap(team, drv, circuit, conf, weather, 0.0, rng)
        records[drv.code] = {
            "team": team,
            "driver": drv,
            "penalty": pen,
            "q1": t1,
            "q2": None,
            "q3": None,
            "best": t1,
            "sectors": (s1, s2, s3),
            "compound": comp,
            "elim": None,
        }

    # Q1 ranking -> advance top q2_cut
    q1_order = sorted(records.values(), key=lambda r: r["q1"])
    for idx, rec in enumerate(q1_order):
        if idx >= q2_cut:
            rec["elim"] = "Q1"

    # Q2
    q2_contenders = q1_order[:q2_cut]
    for rec in q2_contenders:
        team, drv = rec["team"], rec["driver"]
        conf = setup_confidences.get(drv.code, 75.0)
        t2, s1, s2, s3, comp = _simulate_hotlap(team, drv, circuit, conf, weather, 0.28, rng)
        rec["q2"] = t2
        if t2 < rec["best"]:
            rec["best"] = t2
            rec["sectors"] = (s1, s2, s3)
            rec["compound"] = comp

    q2_order = sorted(q2_contenders, key=lambda r: r["q2"])
    for idx, rec in enumerate(q2_order):
        if idx >= q3_cut:
            rec["elim"] = "Q2"

    # Q3
    q3_contenders = q2_order[:q3_cut]
    for rec in q3_contenders:
        team, drv = rec["team"], rec["driver"]
        conf = setup_confidences.get(drv.code, 75.0)
        t3, s1, s2, s3, comp = _simulate_hotlap(team, drv, circuit, conf, weather, 0.52, rng)
        rec["q3"] = t3
        if t3 < rec["best"]:
            rec["best"] = t3
            rec["sectors"] = (s1, s2, s3)
            rec["compound"] = comp

    q3_order = sorted(q3_contenders, key=lambda r: r["q3"])
    final_order = q3_order + q2_order[q3_cut:] + q1_order[q2_cut:]

    # Apply grid penalties preserving relative order of non-penalized cars
    prelim: list[tuple[int, dict]] = []
    for pos_idx, rec in enumerate(final_order, start=1):
        rec["qual_pos"] = pos_idx
        target_slot = pos_idx + rec["penalty"]
        prelim.append((target_slot, rec))

    grid_sorted = [
        rec for _, rec in sorted(prelim, key=lambda item: (item[0], item[1]["qual_pos"]))
    ]
    grid_pos_map = {rec["driver"].code: idx for idx, rec in enumerate(grid_sorted, start=1)}

    entries: list[QualifyingEntry] = []
    for rec in final_order:
        drv = rec["driver"]
        team = rec["team"]
        s1, s2, s3 = rec["sectors"]
        entries.append(
            QualifyingEntry(
                position=rec["qual_pos"],
                grid_position=grid_pos_map[drv.code],
                grid_penalty=rec["penalty"],
                driver_code=drv.code,
                driver_name=drv.name,
                team_code=team.code,
                team_color=team.primary_color,
                q1_time_s=rec["q1"],
                q2_time_s=rec["q2"],
                q3_time_s=rec["q3"],
                best_time_s=rec["best"],
                sector1_s=s1,
                sector2_s=s2,
                sector3_s=s3,
                compound=rec["compound"],
                eliminated_in=rec["elim"],
            )
        )

    from f1ms_engine.commentary import build_qualifying_commentary

    commentary = build_qualifying_commentary(circuit, entries, weather, seed)
    return QualifyingResult(
        session_name=session_name,
        weather=weather,
        entries=entries,
        commentary=commentary,
    )

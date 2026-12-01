"""Deterministic lap-by-lap & sector Formula 1 Grand Prix simulator."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from f1ms_engine.models import (
    DRY_COMPOUNDS,
    CarPlan,
    ChampionshipRules,
    Circuit,
    Compound,
    Driver,
    DriverRaceResult,
    EngineMode,
    ErsMode,
    GrandPrixResult,
    LapCarFrame,
    LapSnapshot,
    PaceMode,
    PitStopRecord,
    PracticeDriverReport,
    QualifyingResult,
    RaceEvent,
    Team,
    TeamStrategySheet,
    Weather,
)
from f1ms_engine.narrator import build_editorial_chronicle, render_classic_txt_report
from f1ms_engine.orders import CompiledOrder, compile_orders, evaluate_orders
from f1ms_engine.qualifying import _car_circuit_score, simulate_qualifying
from f1ms_engine.setup import evaluate_practice_setup
from f1ms_engine.tyres_weather import (
    PACE_TIME_DELTA,
    compute_lap_tyre_wear,
    generate_weather_timeline,
    optimal_compound_for_weather,
    tyre_lap_time_delta,
)
from f1ms_engine.validation import generate_default_strategy_sheet


@dataclass(slots=True)
class _CarState:
    team: Team
    driver: Driver
    seat: int
    plan: CarPlan
    orders: list[CompiledOrder]
    grid_position: int
    position: int
    setup_confidence: float
    compound: Compound
    tyre_wear: float = 0.0
    tyre_age: int = 0
    fuel_kg: float = 105.0
    ers_pct: float = 85.0
    pace: PaceMode = PaceMode.STANDARD
    ers_mode: ErsMode = ErsMode.NEUTRAL
    engine_mode: EngineMode = EngineMode.STANDARD
    total_time_s: float = 0.0
    last_lap_s: float = 0.0
    best_lap_s: float = 9999.0
    sectors: tuple[float, float, float] = (0.0, 0.0, 0.0)
    laps_completed: int = 0
    pits: int = 0
    compounds_used: list[str] = field(default_factory=list)
    stints: list[dict] = field(default_factory=list)
    penalty_seconds: int = 0
    overtakes_made: int = 0
    status: str = "RUNNING"  # RUNNING | DNF
    dnf_reason: str | None = None
    team_order_mode: str = "Free"  # Free | Hold | Swap


def _execute_pit_stop(
    st: _CarState,
    lap: int,
    new_compound: Compound,
    circuit: Circuit,
    rules: ChampionshipRules,
    flag: str,
    fuel_add_kg: float | None,
    rng: random.Random,
) -> PitStopRecord:
    crew = st.team.pit_crew
    sd = st.team.sporting_director
    eng = st.team.engineer_for_seat(st.seat)

    # Sporting director and race engineer coordination tighten stop times & lower errors
    ops_bonus = (sd.pit_ops - 75.0) * 0.008 + (eng.race_management - 75.0) * 0.004
    fatigue_penalty = max(0.0, (crew.fatigue - 30.0) * 0.009)
    stationary = max(1.85, crew.base_stop_time_s - ops_bonus + fatigue_penalty + rng.gauss(0.0, 0.14))

    effective_err = max(0.005, crew.error_rate * (1.15 - sd.pit_ops / 250.0) + crew.fatigue * 0.0005)
    error_occurred = False
    error_reason = None
    if rng.random() < effective_err:
        error_occurred = True
        delay = rng.uniform(1.8, 6.5)
        stationary += delay
        error_reason = rng.choice(
            [
                "tuerca atascada en la rueda delantera derecha",
                "problema con el gato delantero",
                "salida retenida por tráfico en el pit lane (unsafe release evitado)",
                "pistola neumática reemplazada en rueda trasera izquierda",
            ]
        )

    fuel_added = 0.0
    if rules.refueling_enabled:
        target_add = fuel_add_kg if fuel_add_kg is not None else min(55.0, max(15.0, 95.0 - st.fuel_kg))
        fuel_added = round(max(0.0, target_add), 1)
        st.fuel_kg = min(115.0, st.fuel_kg + fuel_added)
        # Refueling rig rate ~ 8 kg/s
        stationary = max(stationary, fuel_added / 8.0 + 1.2)

    # Under SC/VSC pit lane loss is dramatically reduced (~58%)
    pit_loss_mult = 0.56 if flag in ("SC", "VSC") else 1.0
    total_loss = round(circuit.pit_lane_loss_s * pit_loss_mult + (stationary - 2.5), 3)

    from_comp = st.compound
    if st.stints:
        st.stints[-1]["end_lap"] = lap
    st.compound = new_compound
    st.tyre_wear = 0.0
    st.tyre_age = 0
    st.pits += 1
    if new_compound.value not in st.compounds_used:
        st.compounds_used.append(new_compound.value)
    st.stints.append({"compound": new_compound.value, "start_lap": lap, "end_lap": lap})
    st.total_time_s += total_loss
    crew.fatigue = min(100.0, crew.fatigue + 1.2)

    return PitStopRecord(
        lap=lap,
        driver_code=st.driver.code,
        team_code=st.team.code,
        from_compound=from_comp,
        to_compound=new_compound,
        stationary_time_s=round(stationary, 2),
        total_loss_s=total_loss,
        error_occurred=error_occurred,
        error_reason=error_reason,
        fuel_added_kg=fuel_added,
    )


def simulate_race_session(
    teams: list[Team],
    circuit: Circuit,
    rules: ChampionshipRules,
    qualifying: QualifyingResult,
    setup_confidences: dict[str, float],
    strategies: dict[str, TeamStrategySheet],
    seed: int,
    is_sprint: bool = False,
) -> tuple[
    list[DriverRaceResult],
    list[PitStopRecord],
    list[RaceEvent],
    list[LapSnapshot],
    str | None,
    float | None,
    str | None,
    str,
]:
    """Run a full deterministic Grand Prix (or Sprint) lap by lap."""
    rng = random.Random(seed ^ (0x5A11_7777 if is_sprint else 0xF1C4_2026))
    total_laps = max(10, round(circuit.laps * 0.33)) if is_sprint else circuit.laps
    weather_timeline = generate_weather_timeline(total_laps, circuit.rain_probability, rng)

    driver_map = {d.code: (t, d) for t in teams for d in t.race_drivers()}
    compiled_map: dict[str, list[CompiledOrder]] = {}
    for t in teams:
        sheet = strategies.get(t.code) or generate_default_strategy_sheet(t, circuit, rules)
        compiled_map[t.code] = compile_orders(sheet.raw_orders)

    grid_entries = sorted(qualifying.entries, key=lambda e: e.grid_position)
    start_weather, start_wetness = weather_timeline[0]

    states: list[_CarState] = []
    for entry in grid_entries:
        team, drv = driver_map[entry.driver_code]
        sheet = strategies.get(team.code) or generate_default_strategy_sheet(team, circuit, rules)
        plan = sheet.car_plans.get(drv.seat) or generate_default_strategy_sheet(
            team, circuit, rules
        ).car_plans[drv.seat]

        # On a wet start everyone is allowed to fit wet/inter tyres on the grid
        start_comp = plan.start_compound
        if start_weather in (Weather.WET, Weather.MONSOON) and start_comp in DRY_COMPOUNDS:
            start_comp = optimal_compound_for_weather(start_weather, start_wetness)

        fuel_kg = min(40.0, plan.fuel_load_kg) if is_sprint else plan.fuel_load_kg
        if not rules.refueling_enabled and not is_sprint:
            fuel_kg = max(92.0, fuel_kg)

        # Grid staggered start offset (0.28s per slot)
        st = _CarState(
            team=team,
            driver=drv,
            seat=drv.seat,
            plan=plan,
            orders=compiled_map[team.code],
            grid_position=entry.grid_position,
            position=entry.grid_position,
            setup_confidence=setup_confidences.get(drv.code, 75.0),
            compound=start_comp,
            fuel_kg=fuel_kg,
            pace=plan.pace,
            ers_mode=plan.ers,
            engine_mode=plan.engine,
            total_time_s=(entry.grid_position - 1) * 0.28,
            compounds_used=[start_comp.value],
            stints=[{"compound": start_comp.value, "start_lap": 1, "end_lap": total_laps}],
        )
        states.append(st)

    events: list[RaceEvent] = []
    pit_stops: list[PitStopRecord] = []
    snapshots: list[LapSnapshot] = []
    fired_once: set[tuple[int, int]] = set()

    # Lights out launch phase (Turn 1)
    for st in states:
        launch_delta = (80.0 - st.driver.str_start) * 0.022 + rng.gauss(0.0, 0.22)
        st.total_time_s = max(0.0, st.total_time_s + launch_delta)
    states.sort(key=lambda s: s.total_time_s)
    for idx, st in enumerate(states, start=1):
        st.position = idx

    leader_start = states[0]
    events.append(
        RaceEvent(
            lap=1,
            sector=1,
            event_type="START",
            driver_code=leader_start.driver.code,
            team_code=leader_start.team.code,
            message=(
                f"¡Se apagan los semáforos en {circuit.name}! {leader_start.driver.name} "
                f"({leader_start.team.code}) toma el mando al paso por la primera curva."
            ),
        )
    )

    sc_laps_left = 0
    vsc_laps_left = 0
    red_flag_used = False
    had_wet_lap = start_weather != Weather.DRY
    prev_weather = start_weather
    fuel_burn_per_lap = round(92.0 / max(1, circuit.laps), 2)

    for lap in range(1, total_laps + 1):
        weather, wetness = weather_timeline[lap]
        if weather != Weather.DRY:
            had_wet_lap = True

        if weather != prev_weather:
            events.append(
                RaceEvent(
                    lap=lap,
                    sector=1,
                    event_type="WEATHER",
                    driver_code=None,
                    team_code=None,
                    message=f"Cambio meteorológico en pista: condiciones {weather.value} (humedad {int(wetness * 100)}%).",
                )
            )
            prev_weather = weather

        flag = "GREEN"
        if sc_laps_left > 0:
            flag = "SC"
            sc_laps_left -= 1
        elif vsc_laps_left > 0:
            flag = "VSC"
            vsc_laps_left -= 1

        drs_enabled = rules.drs_enabled and flag == "GREEN" and lap >= 3 and weather == Weather.DRY

        running = [s for s in states if s.status == "RUNNING"]
        running.sort(key=lambda s: s.total_time_s)
        for idx, st in enumerate(running, start=1):
            st.position = idx

        # Track evolution improves grip over the race
        track_evo = min(0.75, (lap / max(1, total_laps)) * 0.75)

        # Evaluate AST Pit Wall orders & lap simulation per running car
        for idx, st in enumerate(running):
            ahead = running[idx - 1] if idx > 0 else None
            behind = running[idx + 1] if idx + 1 < len(running) else None
            gap_ahead = round(st.total_time_s - ahead.total_time_s, 3) if ahead else 99.0
            gap_behind = round(behind.total_time_s - st.total_time_s, 3) if behind else 99.0

            teammate_ahead = ahead is not None and ahead.team.code == st.team.code
            teammate_behind = behind is not None and behind.team.code == st.team.code
            pace_diff = round((behind.last_lap_s - st.last_lap_s), 3) if behind and st.last_lap_s else 0.0
            avg_up_wear = sum(st.team.power_unit.wear.values()) / max(1, len(st.team.power_unit.wear))

            ctx = {
                "LAP": lap,
                "TOTAL_LAPS": total_laps,
                "LAPS_LEFT": total_laps - lap,
                "POSITION": st.position,
                "GAP_AHEAD": gap_ahead,
                "GAP_BEHIND": gap_behind,
                "TYRE_WEAR": round(st.tyre_wear, 1),
                "TYRE_AGE": st.tyre_age,
                "TYRE_COMPOUND": st.compound.value,
                "FUEL": round(st.fuel_kg, 1),
                "ERS": round(st.ers_pct, 1),
                "WEATHER": weather.value,
                "TRACK_WETNESS": wetness,
                "SAFETY_CAR": flag == "SC",
                "VSC": flag == "VSC",
                "RED_FLAG": False,
                "DRS_ENABLED": drs_enabled,
                "PIT_COUNT": st.pits,
                "TEAMMATE_AHEAD": teammate_ahead,
                "TEAMMATE_BEHIND": teammate_behind,
                "PACE_DIFF": abs(pace_diff),
                "UP_WEAR": round(avg_up_wear, 1),
            }

            pitted_this_lap = False
            triggered = evaluate_orders(st.orders, st.seat, ctx, fired_once)
            for act in triggered:
                if act.kind == "PACE":
                    st.pace = PaceMode(act.value)
                elif act.kind == "ERS":
                    st.ers_mode = ErsMode(act.value)
                elif act.kind == "ENGINE":
                    st.engine_mode = EngineMode(act.value)
                elif act.kind == "TEAM_ORDER":
                    st.team_order_mode = act.value
                elif act.kind == "RETIRE":
                    st.status = "DNF"
                    st.dnf_reason = "Retirada táctica ordenada desde el muro"
                    events.append(
                        RaceEvent(
                            lap=lap,
                            sector=3,
                            event_type="DNF",
                            driver_code=st.driver.code,
                            team_code=st.team.code,
                            message=f"{st.driver.name} ({st.team.code}) entra en boxes y abandona por orden del muro.",
                        )
                    )
                    break
                elif act.kind == "PIT" and not pitted_this_lap and lap < total_laps:
                    target_comp = Compound(act.value)
                    rec = _execute_pit_stop(
                        st, lap, target_comp, circuit, rules, flag, act.extra_fuel_kg, rng
                    )
                    pit_stops.append(rec)
                    pitted_this_lap = True
                    err_txt = f" — ¡LENTA ({rec.stationary_time_s:.2f}s, {rec.error_reason})!" if rec.error_occurred else f" ({rec.stationary_time_s:.2f}s)"
                    events.append(
                        RaceEvent(
                            lap=lap,
                            sector=3,
                            event_type="PIT",
                            driver_code=st.driver.code,
                            team_code=st.team.code,
                            message=(
                                f"Orden AST en boxes: {st.driver.code} ({st.team.code}) monta "
                                f"{target_comp.value}{err_txt}."
                            ),
                            metadata={"stationary_s": rec.stationary_time_s, "ast": True},
                        )
                    )

            if st.status != "RUNNING":
                continue

            # Race Engineer + Sporting Director intelligent safety fallback (if no AST covered emergencies)
            if not pitted_this_lap and not is_sprint and lap < total_laps - 1:
                need_wet_change = (
                    (weather in (Weather.WET, Weather.MONSOON) and st.compound in DRY_COMPOUNDS)
                    or (weather == Weather.DRY and wetness < 0.12 and st.compound not in DRY_COMPOUNDS)
                )
                need_fuel_stop = rules.refueling_enabled and st.fuel_kg < fuel_burn_per_lap * 2.2
                need_mandatory_compound = (
                    rules.require_two_dry_compounds
                    and not had_wet_lap
                    and len([c for c in st.compounds_used if c in ("Soft", "Medium", "Hard")]) < 2
                    and lap >= total_laps - 4
                )
                need_wear_stop = st.tyre_wear >= 76.0 and lap < total_laps - 3

                if need_wet_change or need_fuel_stop or need_mandatory_compound or need_wear_stop:
                    if weather != Weather.DRY:
                        choice = optimal_compound_for_weather(weather, wetness)
                    else:
                        laps_rem = total_laps - lap
                        if laps_rem <= 14 and Compound.SOFT.value not in st.compounds_used:
                            choice = Compound.SOFT
                        elif st.compound != Compound.HARD and laps_rem > 22:
                            choice = Compound.HARD
                        elif st.compound != Compound.MEDIUM:
                            choice = Compound.MEDIUM
                        else:
                            choice = Compound.HARD
                    rec = _execute_pit_stop(st, lap, choice, circuit, rules, flag, None, rng)
                    pit_stops.append(rec)
                    pitted_this_lap = True
                    err_txt = f" — ¡INCIDENCIA ({rec.stationary_time_s:.2f}s, {rec.error_reason})!" if rec.error_occurred else f" ({rec.stationary_time_s:.2f}s)"
                    events.append(
                        RaceEvent(
                            lap=lap,
                            sector=3,
                            event_type="PIT",
                            driver_code=st.driver.code,
                            team_code=st.team.code,
                            message=f"Parada de {st.driver.code} ({st.team.code}): cambia a {choice.value}{err_txt}.",
                            metadata={"stationary_s": rec.stationary_time_s, "ast": False},
                        )
                    )

            # Mechanical / Reliability DNF check
            avg_pu_wear = sum(st.team.power_unit.wear.values()) / max(1, len(st.team.power_unit.wear))
            eng_stress = 1.45 if st.engine_mode == EngineMode.PUSH else (0.75 if st.engine_mode == EngineMode.SAFE else 1.0)
            rel_rating = (
                0.55 * st.team.power_unit.reliability
                + 0.25 * st.team.car.sidepods
                + 0.20 * st.team.technical_chief.reliability_skill
            )
            dnf_prob = (
                0.00055
                * rules.reliability_failure_scale
                * eng_stress
                * max(0.35, (105.0 - rel_rating) / 22.0)
                * (1.0 + max(0.0, (avg_pu_wear - 45.0) / 35.0))
            )
            if rng.random() < dnf_prob:
                st.status = "DNF"
                st.dnf_reason = rng.choice(
                    [
                        "fallo de la unidad de potencia (ICE)",
                        "problema hidráulico en la caja de cambios",
                        "sobrecalentamiento del sistema ERS",
                        "rotura de suspensión delantera",
                    ]
                )
                events.append(
                    RaceEvent(
                        lap=lap,
                        sector=2,
                        event_type="DNF",
                        driver_code=st.driver.code,
                        team_code=st.team.code,
                        message=f"¡BANDERA AMARILLA! {st.driver.name} ({st.team.code}) abandona: {st.dnf_reason}.",
                    )
                )
                if flag == "GREEN" and rng.random() < circuit.sc_probability * 0.65 and lap < total_laps - 2:
                    if rng.random() < 0.55:
                        sc_laps_left = rng.randint(2, 4)
                        events.append(
                            RaceEvent(
                                lap=lap,
                                sector=2,
                                event_type="SC",
                                driver_code=None,
                                team_code=None,
                                message="¡SAFETY CAR EN PISTA! Dirección de Carrera neutraliza el Gran Premio.",
                            )
                        )
                    else:
                        vsc_laps_left = rng.randint(1, 2)
                        events.append(
                            RaceEvent(
                                lap=lap,
                                sector=2,
                                event_type="VSC",
                                driver_code=None,
                                team_code=None,
                                message="¡VIRTUAL SAFETY CAR (VSC)! Los pilotos reducen ritmo para retirar el monoplaza.",
                            )
                        )
                continue

            # Driver crash / off-track mistake check
            crash_mult = 1.65 if st.pace == PaceMode.ATTACK else (1.25 if st.pace == PaceMode.PUSH else 0.85)
            wet_mult = 1.8 if weather in (Weather.WET, Weather.MONSOON) else 1.0
            crash_prob = 0.00038 * crash_mult * wet_mult * max(0.35, (102.0 - st.driver.con) / 22.0)
            if flag == "GREEN" and rng.random() < crash_prob:
                if rng.random() < 0.42:
                    st.status = "DNF"
                    st.dnf_reason = "accidente contra las protecciones"
                    events.append(
                        RaceEvent(
                            lap=lap,
                            sector=2,
                            event_type="DNF",
                            driver_code=st.driver.code,
                            team_code=st.team.code,
                            message=f"¡ACCIDENTE! {st.driver.name} ({st.team.code}) golpea el muro y queda fuera.",
                        )
                    )
                    if not red_flag_used and lap < total_laps - 6 and rng.random() < 0.22:
                        red_flag_used = True
                        events.append(
                            RaceEvent(
                                lap=lap,
                                sector=3,
                                event_type="RED_FLAG",
                                driver_code=None,
                                team_code=None,
                                message="¡BANDERA ROJA! Carrera detenida para reparar las barreras. Cambio libre de neumáticos.",
                            )
                        )
                        # Bunch field cleanly on restart
                        leader_t = running[0].total_time_s
                        for r_idx, other in enumerate(running):
                            if other.status == "RUNNING":
                                other.total_time_s = leader_t + r_idx * 0.32
                    elif lap < total_laps - 2:
                        sc_laps_left = rng.randint(2, 4)
                        events.append(
                            RaceEvent(
                                lap=lap,
                                sector=2,
                                event_type="SC",
                                driver_code=None,
                                team_code=None,
                                message="¡SAFETY CAR desplegado tras el accidente en pista!",
                            )
                        )
                    continue
                else:
                    # Minor off-track excursion or track-limits penalty
                    st.total_time_s += rng.uniform(1.6, 3.8)
                    if rng.random() < 0.25:
                        st.penalty_seconds += 5
                        events.append(
                            RaceEvent(
                                lap=lap,
                                sector=2,
                                event_type="PENALTY",
                                driver_code=st.driver.code,
                                team_code=st.team.code,
                                message=f"Sanción de +5s a {st.driver.code} ({st.team.code}) por reiterar límites de pista.",
                            )
                        )

            # --- Lap time physics ---
            car_score = _car_circuit_score(st.team, circuit)
            drv_pace = 0.70 * st.driver.pac + 0.15 * st.driver.con + 0.15 * (
                st.driver.wet if weather != Weather.DRY else st.driver.tyr
            )
            car_delta = (82.0 - car_score) * 0.056
            drv_delta = (82.0 - drv_pace) * 0.030
            setup_delta = (100.0 - st.setup_confidence) * 0.008

            # Fuel mass effect (~0.032s per kg)
            fuel_delta = st.fuel_kg * 0.032

            # Tyre & weather physics
            tyre_delta = tyre_lap_time_delta(st.compound, st.tyre_wear, st.tyre_age, weather, wetness)

            # Pace / ERS / Engine deltas
            pace_delta = PACE_TIME_DELTA[st.pace]
            ers_delta = 0.0
            if st.ers_mode == ErsMode.OVERTAKE and st.ers_pct >= 12.0:
                ers_delta = -0.34
                st.ers_pct = max(0.0, st.ers_pct - 14.0)
            elif st.ers_mode == ErsMode.DEPLOY and st.ers_pct >= 8.0:
                ers_delta = -0.18
                st.ers_pct = max(0.0, st.ers_pct - 7.5)
            elif st.ers_mode == ErsMode.HARVEST:
                ers_delta = 0.24
                st.ers_pct = min(100.0, st.ers_pct + 11.0)
            else:
                st.ers_pct = min(100.0, st.ers_pct + 2.5)

            engine_delta = -0.16 if st.engine_mode == EngineMode.PUSH else (0.18 if st.engine_mode == EngineMode.SAFE else 0.0)

            # Dirty air & DRS interaction when following closely
            dirty_air_delta = 0.0
            drs_delta = 0.0
            if ahead and gap_ahead < 1.8 and flag == "GREEN":
                dirty_air_mitigation = st.team.head_of_aero.dirty_air_control / 100.0
                dirty_air_delta = 0.34 * (1.25 - dirty_air_mitigation * 0.65)
                if drs_enabled and gap_ahead <= 1.0:
                    drs_eff = (st.team.head_of_aero.drs_efficiency / 100.0) * 0.28
                    drs_delta = -(0.22 + drs_eff) * min(3, max(1, circuit.drs_zones)) * 0.55

            sigma = max(0.08, 0.26 - (st.driver.con / 100.0) * 0.16)
            lap_time = (
                circuit.base_lap_time_s
                + car_delta
                + drv_delta
                + setup_delta
                + fuel_delta
                + tyre_delta
                + pace_delta
                + ers_delta
                + engine_delta
                + dirty_air_delta
                + drs_delta
                - track_evo
                + rng.gauss(0.0, sigma)
            )
            if flag == "SC":
                lap_time = circuit.base_lap_time_s * 1.36
            elif flag == "VSC":
                lap_time = circuit.base_lap_time_s * 1.24

            lap_time = round(max(circuit.base_lap_time_s * 0.90, lap_time), 3)
            s1 = round(lap_time * rng.uniform(0.30, 0.34), 3)
            s2 = round(lap_time * rng.uniform(0.34, 0.38), 3)
            s3 = round(lap_time - s1 - s2, 3)

            st.last_lap_s = lap_time
            st.sectors = (s1, s2, s3)
            st.total_time_s += lap_time
            st.laps_completed = lap
            if flag == "GREEN" and not pitted_this_lap and lap_time < st.best_lap_s:
                st.best_lap_s = lap_time

            # Update fuel and tyre wear
            st.fuel_kg = max(1.0, st.fuel_kg - fuel_burn_per_lap * (0.45 if flag == "SC" else 1.0))
            st.tyre_wear = min(
                100.0,
                st.tyre_wear
                + compute_lap_tyre_wear(
                    st.compound,
                    circuit.tyre_abrasion,
                    st.pace,
                    st.driver.tyr,
                    st.team.car.suspension,
                    wetness,
                    flag in ("SC", "VSC"),
                ),
            )
            st.tyre_age += 1

        # Resolve overtaking battles, team orders, and SC bunching
        running = [s for s in states if s.status == "RUNNING"]
        if flag == "SC" and len(running) > 1:
            running.sort(key=lambda s: s.total_time_s)
            base_t = running[0].total_time_s
            for r_idx, car in enumerate(running):
                # Compress pack behind Safety Car
                target_t = base_t + r_idx * 0.45
                if car.total_time_s > target_t:
                    car.total_time_s = round(car.total_time_s - (car.total_time_s - target_t) * 0.65, 3)
        elif flag == "GREEN":
            # Prevent unrealistic instant passes on hard-to-overtake circuits (Monaco, Hungaroring)
            prev_order = {s.driver.code: s.position for s in running}
            running.sort(key=lambda s: s.total_time_s)
            for i in range(1, len(running)):
                front = running[i - 1]
                back = running[i]
                # Team order Swap
                if (
                    front.team.code == back.team.code
                    and (front.team_order_mode == "Swap" or back.team_order_mode == "Swap")
                    and (back.total_time_s - front.total_time_s) < 1.2
                ):
                    front.total_time_s, back.total_time_s = back.total_time_s + 0.18, front.total_time_s
                    front.team_order_mode = "Free"
                    back.team_order_mode = "Free"
                    events.append(
                        RaceEvent(
                            lap=lap,
                            sector=2,
                            event_type="AST_ORDER",
                            driver_code=back.driver.code,
                            team_code=back.team.code,
                            message=f"Orden de equipo ({front.team.code}): {front.driver.code} cede posición a {back.driver.code}.",
                        )
                    )
                    continue

                if prev_order[front.driver.code] > prev_order[back.driver.code]:
                    # 'front' just passed 'back'; test overtaking difficulty vs driver skill
                    pass_skill = (front.driver.ovt - back.driver.def_rating) * 0.008
                    pass_prob = max(0.25, min(0.95, 1.05 - circuit.overtaking_difficulty * 0.55 + pass_skill))
                    if rng.random() > pass_prob:
                        # Blocked! Defender holds position by 0.14s
                        front.total_time_s = round(back.total_time_s + 0.14, 3)
                    else:
                        front.overtakes_made += 1
                        if i <= 6 or rng.random() < 0.25:
                            events.append(
                                RaceEvent(
                                    lap=lap,
                                    sector=rng.choice([1, 2, 3]),
                                    event_type="OVERTAKE",
                                    driver_code=front.driver.code,
                                    team_code=front.team.code,
                                    message=(
                                        f"¡Adelantamiento por P{i}! {front.driver.code} ({front.team.code}) "
                                        f"supera a {back.driver.code} ({back.team.code})."
                                    ),
                                )
                            )

        running.sort(key=lambda s: s.total_time_s)
        leader_time = running[0].total_time_s if running else 0.0
        frames: list[LapCarFrame] = []
        for idx, st in enumerate(running, start=1):
            st.position = idx
            gap = round(st.total_time_s - leader_time, 3)
            interval = round(st.total_time_s - running[idx - 2].total_time_s, 3) if idx > 1 else 0.0
            # Normalized track position (0..1) relative to leader for smooth 2D SVG map
            rel_progress = (1.0 - (gap / max(circuit.base_lap_time_s, 1.0))) % 1.0
            frames.append(
                LapCarFrame(
                    driver_code=st.driver.code,
                    team_code=st.team.code,
                    team_color=st.team.primary_color,
                    position=idx,
                    lap=lap,
                    total_time_s=round(st.total_time_s, 3),
                    gap_to_leader_s=gap,
                    interval_s=interval,
                    last_lap_s=st.last_lap_s,
                    sector1_s=st.sectors[0],
                    sector2_s=st.sectors[1],
                    sector3_s=st.sectors[2],
                    compound=st.compound.value,
                    tyre_wear=round(st.tyre_wear, 1),
                    tyre_age=st.tyre_age,
                    ers_pct=round(st.ers_pct, 1),
                    fuel_kg=round(st.fuel_kg, 1),
                    pits=st.pits,
                    track_progress=round(rel_progress, 4),
                    status="RUNNING",
                )
            )
        for st in states:
            if st.status != "RUNNING":
                frames.append(
                    LapCarFrame(
                        driver_code=st.driver.code,
                        team_code=st.team.code,
                        team_color=st.team.primary_color,
                        position=len(frames) + 1,
                        lap=st.laps_completed,
                        total_time_s=round(st.total_time_s, 3),
                        gap_to_leader_s=999.0,
                        interval_s=0.0,
                        last_lap_s=st.last_lap_s,
                        sector1_s=st.sectors[0],
                        sector2_s=st.sectors[1],
                        sector3_s=st.sectors[2],
                        compound=st.compound.value,
                        tyre_wear=round(st.tyre_wear, 1),
                        tyre_age=st.tyre_age,
                        ers_pct=0.0,
                        fuel_kg=round(st.fuel_kg, 1),
                        pits=st.pits,
                        track_progress=0.0,
                        status="DNF",
                    )
                )
        snapshots.append(
            LapSnapshot(
                lap=lap,
                weather=weather.value,
                track_wetness=wetness,
                flag=flag,
                cars=frames,
            )
        )

    # Enforce mandatory 2 dry compounds rule on fully dry main races
    if not is_sprint and rules.require_two_dry_compounds and not had_wet_lap:
        for st in states:
            if st.status == "RUNNING":
                dry_used = {c for c in st.compounds_used if c in ("Soft", "Medium", "Hard")}
                if len(dry_used) < 2:
                    st.penalty_seconds += 30
                    events.append(
                        RaceEvent(
                            lap=total_laps,
                            sector=3,
                            event_type="PENALTY",
                            driver_code=st.driver.code,
                            team_code=st.team.code,
                            message=(
                                f"Sanción reglamentaria de +30s a {st.driver.code} ({st.team.code}) "
                                "por no emplear al menos 2 compuestos secos distintos."
                            ),
                        )
                    )

    # Final classification applying time penalties
    finishers = [s for s in states if s.status == "RUNNING"]
    dnfs = sorted([s for s in states if s.status != "RUNNING"], key=lambda s: -s.laps_completed)
    finishers.sort(key=lambda s: s.total_time_s + s.penalty_seconds)

    fastest_lap_driver: str | None = None
    fastest_lap_time: float | None = None
    for st in finishers:
        if st.best_lap_s < 9000.0 and (fastest_lap_time is None or st.best_lap_s < fastest_lap_time):
            fastest_lap_time = st.best_lap_s
            fastest_lap_driver = st.driver.code

    if fastest_lap_driver and fastest_lap_time:
        fl_st = next(s for s in finishers if s.driver.code == fastest_lap_driver)
        events.append(
            RaceEvent(
                lap=total_laps,
                sector=3,
                event_type="FASTEST_LAP",
                driver_code=fl_st.driver.code,
                team_code=fl_st.team.code,
                message=f"Vuelta rápida del GP (púrpura): {fl_st.driver.name} ({fl_st.team.code}) con {fastest_lap_time:.3f}s.",
            )
        )

    pts_table = rules.sprint_points if is_sprint else rules.race_points
    win_total = (finishers[0].total_time_s + finishers[0].penalty_seconds) if finishers else 0.0

    classification: list[DriverRaceResult] = []
    ordered_all = finishers + dnfs
    best_dotd_score = -999.0
    dotd_driver: str | None = None

    for pos, st in enumerate(ordered_all, start=1):
        if st.stints:
            st.stints[-1]["end_lap"] = st.laps_completed
        eff_total = round(st.total_time_s + st.penalty_seconds, 3)
        gap = round(eff_total - win_total, 3) if st.status == "RUNNING" else 0.0
        pts = pts_table[pos - 1] if (st.status == "RUNNING" and pos - 1 < len(pts_table)) else 0
        is_fl = st.driver.code == fastest_lap_driver
        if (
            not is_sprint
            and is_fl
            and rules.fastest_lap_point
            and st.status == "RUNNING"
            and pos <= rules.fastest_lap_top_n
        ):
            pts += 1

        gained = st.grid_position - pos
        raw_rating = 7.0 + max(-2.2, min(2.4, gained * 0.28 + st.overtakes_made * 0.16))
        if pos == 1:
            raw_rating += 1.2
        elif pos <= 3:
            raw_rating += 0.6
        if is_fl:
            raw_rating += 0.3
        if st.status != "RUNNING":
            raw_rating = max(4.0, raw_rating - 1.5)
        rating = round(max(1.0, min(10.0, raw_rating)), 1)

        if st.status == "RUNNING":
            dotd_score = rating + gained * 0.35 + (1.0 if pos == 1 else 0.0)
            if dotd_score > best_dotd_score:
                best_dotd_score = dotd_score
                dotd_driver = st.driver.code

        classification.append(
            DriverRaceResult(
                position=pos,
                grid_position=st.grid_position,
                positions_gained=gained,
                driver_code=st.driver.code,
                driver_name=st.driver.name,
                team_code=st.team.code,
                team_name=st.team.name,
                team_color=st.team.primary_color,
                laps_completed=st.laps_completed,
                total_time_s=eff_total,
                gap_to_leader_s=gap,
                best_lap_s=round(st.best_lap_s, 3) if st.best_lap_s < 9000 else 0.0,
                points=pts,
                fastest_lap=is_fl,
                pits=st.pits,
                compounds_used=list(st.compounds_used),
                penalty_seconds=st.penalty_seconds,
                status="FINISHED" if st.status == "RUNNING" else "DNF",
                dnf_reason=st.dnf_reason,
                rating=rating,
                overtakes_made=st.overtakes_made,
                stints=list(st.stints),
            )
        )

    if classification:
        w = classification[0]
        events.append(
            RaceEvent(
                lap=total_laps,
                sector=3,
                event_type="FINISH",
                driver_code=w.driver_code,
                team_code=w.team_code,
                message=f"¡BANDERA A CUADROS! {w.driver_name} ({w.team_name}) gana en {circuit.name}.",
            )
        )

    weather_summary = "Mixto / Lluvia variable" if had_wet_lap else "Seco"
    return (
        classification,
        pit_stops,
        events,
        snapshots,
        fastest_lap_driver,
        fastest_lap_time,
        dotd_driver,
        weather_summary,
    )


def simulate_grand_prix(
    teams: list[Team],
    circuit: Circuit,
    rules: ChampionshipRules,
    strategies: dict[str, TeamStrategySheet] | None = None,
    seed: int = 42,
    is_sprint_weekend: bool = False,
    practice_reports: list[PracticeDriverReport] | None = None,
    qualifying_result: QualifyingResult | None = None,
    seal_metadata: dict[str, str] | None = None,
) -> GrandPrixResult:
    """Orchestrate a complete GP weekend: FP1-FP3 -> Qualy -> [Sprint] -> Race + Editorial & .txt."""
    strats: dict[str, TeamStrategySheet] = dict(strategies or {})
    for team in teams:
        if team.code not in strats:
            strats[team.code] = generate_default_strategy_sheet(team, circuit, rules)

    # 1. Free Practice (or reuse already-run FP1-FP3 reports)
    if practice_reports is None:
        practice_reports = []
        for team in teams:
            sheet = strats[team.code]
            for drv in team.race_drivers():
                plan = sheet.car_plans.get(drv.seat) or generate_default_strategy_sheet(
                    team, circuit, rules
                ).car_plans[drv.seat]
                eng = team.engineer_for_seat(drv.seat)
                practice_reports.append(
                    evaluate_practice_setup(team, drv, eng, circuit, plan.setup, seed)
                )

    confidences = {r.driver_code: r.setup_confidence for r in practice_reports}

    # 2. Qualifying (or reuse already-run Qualifying)
    if qualifying_result is None:
        qualifying_result = simulate_qualifying(
            teams=teams,
            circuit=circuit,
            rules=rules,
            setup_confidences=confidences,
            strategies=strats,
            seed=seed,
        )

    # 3. Optional Sprint
    sprint_classification: list[DriverRaceResult] | None = None
    if is_sprint_weekend and rules.sprint_points:
        sprint_qualy = simulate_qualifying(
            teams=teams,
            circuit=circuit,
            rules=rules,
            setup_confidences=confidences,
            strategies=strats,
            seed=seed + 77,
            session_name="Sprint Shootout",
        )
        sprint_classification, *_ = simulate_race_session(
            teams=teams,
            circuit=circuit,
            rules=rules,
            qualifying=sprint_qualy,
            setup_confidences=confidences,
            strategies=strats,
            seed=seed + 77,
            is_sprint=True,
        )

    # 4. Main Grand Prix Race
    (
        classification,
        pit_stops,
        events,
        snapshots,
        fl_driver,
        fl_time,
        dotd,
        weather_summary,
    ) = simulate_race_session(
        teams=teams,
        circuit=circuit,
        rules=rules,
        qualifying=qualifying_result,
        setup_confidences=confidences,
        strategies=strats,
        seed=seed,
        is_sprint=False,
    )

    chronicle = build_editorial_chronicle(
        circuit=circuit,
        qualifying=qualifying_result,
        classification=classification,
        pit_stops=pit_stops,
        events=events,
        weather_summary=weather_summary,
        fastest_lap_driver=fl_driver,
        fastest_lap_time=fl_time,
        driver_of_the_day=dotd,
    )

    txt_report = render_classic_txt_report(
        circuit=circuit,
        seed=seed,
        weather_summary=weather_summary,
        qualifying=qualifying_result,
        classification=classification,
        pit_stops=pit_stops,
        events=events,
        chronicle=chronicle,
        fastest_lap_driver=fl_driver,
        fastest_lap_time=fl_time,
        driver_of_the_day=dotd,
        seal_metadata=seal_metadata,
    )

    return GrandPrixResult(
        seed=seed,
        circuit_slug=circuit.slug,
        circuit_name=circuit.name,
        is_sprint_weekend=is_sprint_weekend,
        weather_summary=weather_summary,
        practice=practice_reports,
        qualifying=qualifying_result,
        sprint=sprint_classification,
        race_classification=classification,
        fastest_lap_driver=fl_driver,
        fastest_lap_time_s=fl_time,
        driver_of_the_day=dotd,
        pit_stops=pit_stops,
        events=events,
        lap_snapshots=snapshots,
        editorial_chronicle=chronicle,
        txt_report=txt_report,
    )

"""Comprehensive unit tests for f1ms_engine."""

from __future__ import annotations

import pytest
from f1ms_engine import (
    CarPlan,
    CarSetup,
    CarSpec,
    ChampionshipRules,
    Circuit,
    Compound,
    DevelopmentProjectRequest,
    Driver,
    EngineMode,
    EraPreset,
    ErsMode,
    OrderSyntaxError,
    PaceMode,
    PartType,
    PitFocus,
    PowerUnitPart,
    PowerUnitSpec,
    ProjectKind,
    RaceEngineer,
    SponsorContract,
    Team,
    TeamStrategySheet,
    apply_post_gp_wear_and_recovery,
    autofix_strategy_sheet,
    compile_orders,
    evaluate_orders,
    evaluate_practice_setup,
    execute_development_project,
    generate_scouting_pool,
    install_new_pu_component,
    rollover_season,
    settle_gp_sponsors,
    simulate_grand_prix,
    train_pit_crew,
    validate_strategy_sheet,
)


def _sample_circuit() -> Circuit:
    return Circuit(
        id="barcelona",
        slug="barcelona",
        name="Circuit de Barcelona-Catalunya",
        country="Spain",
        laps=32,
        lap_length_km=4.657,
        base_lap_time_s=76.5,
        pit_lane_loss_s=21.5,
        high_speed_weight=0.35,
        medium_speed_weight=0.30,
        low_speed_weight=0.15,
        power_weight=0.20,
        tyre_abrasion=1.25,
        overtaking_difficulty=0.60,
        rain_probability=0.0,
        sc_probability=0.35,
        drs_zones=2,
        ideal_setup=CarSetup(68, 72, 55, 62, 50),
        svg_points=[(100, 300), (450, 120), (850, 260), (650, 480), (200, 460)],
    )


def _sample_teams() -> list[Team]:
    t1 = Team(
        id="t1",
        code="FER",
        name="Scuderia Ferrari",
        primary_color="#dc0000",
        budget_usd=60_000_000,
        drivers=[
            Driver("d1", "LEC", "Charles Leclerc", 16, "MON", 27, 94, 1, 93, 91, 89, 88, 86, 87, 88, 87, 86),
            Driver("d2", "HAM", "Lewis Hamilton", 44, "GBR", 39, 95, 2, 90, 92, 91, 90, 93, 95, 89, 92, 91),
        ],
        race_engineers=[
            RaceEngineer("Bryan Bozzi", assigned_seat=1, setup_feedback=85, communication=84, driver_affinity=78),
            RaceEngineer("Riccardo Adami", assigned_seat=2, setup_feedback=86, communication=85, driver_affinity=72),
        ],
        car=CarSpec(front_wing=88, rear_wing=87, floor=89, sidepods=86, chassis=88, suspension=87),
        power_unit=PowerUnitSpec(supplier_name="Ferrari", is_works_manufacturer=True, ice=90, turbo=89, ers=88, gearbox=88),
        sponsors=[SponsorContract("HP", 1_500_000, "PODIUM", 2_000_000)],
    )
    t2 = Team(
        id="t2",
        code="MCL",
        name="McLaren F1 Team",
        primary_color="#ff8000",
        budget_usd=55_000_000,
        drivers=[
            Driver("d3", "NOR", "Lando Norris", 4, "GBR", 25, 95, 1, 92, 91, 88, 86, 89, 90, 84, 88, 87),
            Driver("d4", "PIA", "Oscar Piastri", 81, "AUS", 23, 95, 2, 88, 89, 89, 88, 87, 85, 88, 90, 86),
        ],
        race_engineers=[
            RaceEngineer("Will Joseph", assigned_seat=1, setup_feedback=88, communication=89, driver_affinity=85),
            RaceEngineer("Tom Stallard", assigned_seat=2, setup_feedback=86, communication=86, driver_affinity=80),
        ],
        car=CarSpec(front_wing=90, rear_wing=89, floor=91, sidepods=88, chassis=89, suspension=90),
        power_unit=PowerUnitSpec(supplier_name="Mercedes", is_works_manufacturer=False, ice=89, turbo=88, ers=89, gearbox=88),
        sponsors=[SponsorContract("OKX", 1_200_000, "BOTH_POINTS", 1_500_000)],
    )
    t3 = Team(
        id="t3",
        code="AST",
        name="Aston Martin Aramco",
        primary_color="#006f62",
        budget_usd=45_000_000,
        drivers=[
            Driver("d5", "ALO", "Fernando Alonso", 14, "ESP", 43, 94, 1, 88, 90, 93, 95, 91, 92, 95, 94, 96),
            Driver("d6", "STR", "Lance Stroll", 18, "CAN", 26, 82, 2, 76, 77, 78, 75, 76, 82, 81, 74, 73),
        ],
        car=CarSpec(front_wing=79, rear_wing=78, floor=80, sidepods=79, chassis=80, suspension=79),
        power_unit=PowerUnitSpec(supplier_name="Honda", is_works_manufacturer=False, ice=88, turbo=88, ers=87, gearbox=86),
    )
    return [t1, t2, t3]


def test_ast_orders_parsing_and_once_semantics() -> None:
    orders = compile_orders(
        [
            "# Pit wall strategy",
            "IF (SAFETY_CAR == TRUE OR VSC == TRUE) AND LAP >= 12 THEN ONCE PIT CAR 1 Hard",
            "IF TYRE_WEAR >= 70 AND NOT (LAP >= TOTAL_LAPS - 3) THEN PACE CAR 1 Conserve",
            "IF TEAMMATE_BEHIND == TRUE AND GAP_BEHIND <= 0.8 THEN ONCE TEAM_ORDER Swap",
        ]
    )
    assert len(orders) == 3

    fired: set[tuple[int, int]] = set()
    ctx = {
        "SAFETY_CAR": True,
        "VSC": False,
        "LAP": 15,
        "TOTAL_LAPS": 50,
        "TYRE_WEAR": 74.0,
        "TEAMMATE_BEHIND": True,
        "GAP_BEHIND": 0.5,
    }
    first = evaluate_orders(orders, seat=1, ctx=ctx, fired_once_keys=fired)
    assert [a.kind for a in first] == ["PIT", "PACE", "TEAM_ORDER"]

    # ONCE orders must not fire a second time for seat 1, while non-ONCE PACE still triggers
    second = evaluate_orders(orders, seat=1, ctx=ctx, fired_once_keys=fired)
    assert [a.kind for a in second] == ["PACE"]

    with pytest.raises(OrderSyntaxError):
        compile_orders(["IF LAP > 10 THEN FLY CAR 1"])


def test_practice_setup_feedback_reflects_proximity() -> None:
    circuit = _sample_circuit()
    team = _sample_teams()[0]
    drv = team.race_drivers()[0]
    eng = team.engineer_for_seat(1)

    good = evaluate_practice_setup(team, drv, eng, circuit, circuit.ideal_setup, seed=10)
    bad = evaluate_practice_setup(team, drv, eng, circuit, CarSetup(5, 5, 5, 5, 5), seed=10)
    assert good.setup_confidence > bad.setup_confidence + 30.0
    assert good.best_lap_s < bad.best_lap_s
    assert len(good.parameters) == 5


def test_grand_prix_determinism_and_sprint_weekend() -> None:
    circuit = _sample_circuit()
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)

    res_a = simulate_grand_prix(_sample_teams(), circuit, rules, seed=2026, is_sprint_weekend=True)
    res_b = simulate_grand_prix(_sample_teams(), circuit, rules, seed=2026, is_sprint_weekend=True)

    assert [r.driver_code for r in res_a.race_classification] == [
        r.driver_code for r in res_b.race_classification
    ]
    assert [r.total_time_s for r in res_a.race_classification] == [
        r.total_time_s for r in res_b.race_classification
    ]
    assert res_a.sprint is not None and len(res_a.sprint) == 6
    assert len(res_a.lap_snapshots) == circuit.laps
    assert "F1MS SECURITY SEAL" in res_a.txt_report
    assert len(res_a.editorial_chronicle["sections"]) == 6


def test_r_and_d_works_vs_customer_and_cost_cap() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    works_team, customer_team, _ = _sample_teams()

    # Customer cannot redesign works ICE hardware
    denied = execute_development_project(
        customer_team,
        DevelopmentProjectRequest("POWER_UNIT", PowerUnitPart.ICE.value, ProjectKind.DESIGN, 5),
        rules,
    )
    assert not denied.accepted

    # Customer CAN upgrade ERS mapping and Aero parts
    ok_map = execute_development_project(
        customer_team,
        DevelopmentProjectRequest("POWER_UNIT", "ers_mapping", ProjectKind.DESIGN, 6),
        rules,
    )
    assert ok_map.accepted and ok_map.rating_gain > 0

    # Works team CAN upgrade ICE and Aero floor with ATR hours
    ok_ice = execute_development_project(
        works_team,
        DevelopmentProjectRequest("POWER_UNIT", PowerUnitPart.ICE.value, ProjectKind.DESIGN, 8),
        rules,
    )
    assert ok_ice.accepted and ok_ice.rating_gain > 0

    ok_res = execute_development_project(
        works_team,
        DevelopmentProjectRequest("CAR", PartType.FLOOR.value, ProjectKind.RESEARCH, 6, atr_hours=15, cfd_runs=5),
        rules,
    )
    assert ok_res.accepted and works_team.car.next_season_research["floor"] > 0


def test_pit_crew_pu_quotas_scouting_sponsors_and_rollover() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    teams = _sample_teams()
    fer = teams[0]

    train_rep = train_pit_crew(fer, PitFocus.SPEED)
    assert train_rep.new_stop_time_s < train_rep.old_stop_time_s
    assert train_rep.new_fatigue > train_rep.old_fatigue

    rec_rep = train_pit_crew(fer, PitFocus.RECOVERY)
    assert rec_rep.new_fatigue < rec_rep.old_fatigue

    # Exceed ICE quota (default 4)
    for _ in range(3):
        pen, _ = install_new_pu_component(fer, PowerUnitPart.ICE, rules)
        assert pen == 0
    pen_extra, msg = install_new_pu_component(fer, PowerUnitPart.ICE, rules)
    assert pen_extra == 10
    assert "+10" in msg

    deltas = apply_post_gp_wear_and_recovery(fer)
    assert deltas["ice"] > 0

    pool = generate_scouting_pool(seed=99, count=14)
    assert len(pool) == 14
    assert any(c.category == "DRIVER" for c in pool)
    assert any(c.category == "TECHNICAL_CHIEF" for c in pool)

    res = simulate_grand_prix(teams, _sample_circuit(), rules, seed=55)
    settlement = settle_gp_sponsors(fer, res.qualifying, res.race_classification)
    assert settlement.base_payout_usd == 1_500_000

    rollover = rollover_season(teams, ["FER", "MCL", "AST"], regulation_change_severity=0.15, rules=rules)
    assert rollover["FER"]["prize_usd"] > rollover["AST"]["prize_usd"]
    assert rollover["AST"]["new_atr_hours"] > rollover["FER"]["new_atr_hours"]


def test_strategy_validation_and_autofix() -> None:
    circuit = _sample_circuit()
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    team = _sample_teams()[0]

    ko = validate_strategy_sheet(team, None, rules)
    assert ko.status == "KO"

    bad_sheet = TeamStrategySheet(
        team_code=team.code,
        car_plans={
            1: CarPlan(1, "LEC", Compound.SOFT, PaceMode.STANDARD, ErsMode.NEUTRAL, EngineMode.STANDARD, 250.0, CarSetup(150, -5, 50, 50, 50))
        },
        raw_orders=["IF INVALID SYNTAX"],
    )
    err = validate_strategy_sheet(team, bad_sheet, rules)
    assert err.status == "ERRORS"

    fixed = autofix_strategy_sheet(team, bad_sheet, circuit, rules)
    ok = validate_strategy_sheet(team, fixed, rules)
    assert ok.status == "OK"


def test_practice_setup_determinism_across_pythonhashseed() -> None:
    import json
    import os
    import subprocess
    import sys

    snippet = (
        "import json; "
        "from dataclasses import asdict; "
        "from f1ms_engine.models import CarSetup, Circuit, Driver, RaceEngineer, Team; "
        "from f1ms_engine.setup import evaluate_practice_setup; "
        "drv = Driver('d1', 'VER', 'Max Verstappen', 1, 'NED', 27, 98, 1); "
        "eng = RaceEngineer('GP', 1); "
        "team = Team('t1', 'RBR', 'Red Bull', drivers=[drv], race_engineers=[eng]); "
        "circ = Circuit('monza', 'monza', 'Monza', 'Italy', 53, 5.79, 81.0, 23.0, "
        "0.30, 0.25, 0.15, 0.30, 1.0, 0.4, 0.1, 0.3, 2, CarSetup(35, 35, 55, 50, 58), [(0, 0), (100, 100)]); "
        "rep = evaluate_practice_setup(team, drv, eng, circ, CarSetup(40, 42, 55, 50, 58), seed=2025); "
        "print(json.dumps(asdict(rep), sort_keys=True))"
    )
    outputs = []
    for hash_seed in ("1", "987654321"):
        env = {**os.environ, "PYTHONHASHSEED": hash_seed}
        proc = subprocess.run(
            [sys.executable, "-c", snippet],
            capture_output=True,
            text=True,
            check=True,
            env=env,
        )
        outputs.append(json.loads(proc.stdout))
    assert outputs[0] == outputs[1]


def test_r_and_d_blocks_attribute_mutation_and_applies_customer_pu_research() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    customer = _sample_teams()[1]
    assert customer.power_unit.is_works_manufacturer is False

    # Exploit attempt: overwrite is_works_manufacturer via setattr
    exploit = execute_development_project(
        customer,
        DevelopmentProjectRequest("POWER_UNIT", "is_works_manufacturer", ProjectKind.DESIGN, 5),
        rules,
    )
    assert not exploit.accepted
    assert customer.power_unit.is_works_manufacturer is False

    # Invalid part name rejected cleanly without crashing
    bogus = execute_development_project(
        customer,
        DevelopmentProjectRequest("CAR", "warp_drive", ProjectKind.DESIGN, 5),
        rules,
    )
    assert not bogus.accepted

    # Customer RESEARCH on cooling_package must actually protect/boost it on rollover
    before_cool = customer.power_unit.cooling_package
    res = execute_development_project(
        customer,
        DevelopmentProjectRequest("POWER_UNIT", "cooling_package", ProjectKind.RESEARCH, 6, atr_hours=10),
        rules,
    )
    assert res.accepted and customer.power_unit.next_season_research["cooling_package"] > 0
    rollover_season([customer], [customer.code], regulation_change_severity=0.05, rules=rules)
    assert customer.power_unit.cooling_package > before_cool
    assert customer.power_unit.next_season_research["cooling_package"] == 0.0


def test_orders_parser_blocks_recursion_dos_invalid_fuel_and_negative_penalties() -> None:
    from f1ms_engine.orders import parse_order

    deep_expr = "IF " + "(" * 80 + "LAP >= 1" + ")" * 80 + " THEN PIT CAR 1 Hard"
    with pytest.raises(OrderSyntaxError):
        parse_order(deep_expr)

    with pytest.raises(OrderSyntaxError):
        parse_order("IF LAP == 10 THEN PIT CAR 1 Hard NOTAFLOAT")

    team = _sample_teams()[0]
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    sheet = TeamStrategySheet(
        team_code=team.code,
        car_plans={
            1: CarPlan(1, "LEC"),
            2: CarPlan(2, "HAM"),
        },
        grid_penalties={1: -20},
    )
    val = validate_strategy_sheet(team, sheet, rules)
    assert val.status == "ERRORS"


def test_sprint_excludes_main_gp_grid_penalties_and_enforces_fuel_floor() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    teams = _sample_teams()
    circuit = _sample_circuit()
    strategies = {
        "FER": TeamStrategySheet(
            team_code="FER",
            car_plans={
                1: CarPlan(1, "LEC", fuel_load_kg=10.0),
                2: CarPlan(2, "HAM", fuel_load_kg=10.0),
            },
            grid_penalties={1: 10},
        )
    }
    res = simulate_grand_prix(teams, circuit, rules, strategies=strategies, seed=101, is_sprint_weekend=True)
    # Main GP qualifying applies +10 grid penalty to LEC
    lec_q = next(e for e in res.qualifying.entries if e.driver_code == "LEC")
    assert lec_q.grid_penalty == 10
    assert lec_q.grid_position == len(res.qualifying.entries)
    # Sprint completes cleanly without 10kg fuel starvation
    assert res.sprint is not None
    lec_sprint = next(r for r in res.sprint if r.driver_code == "LEC")
    assert lec_sprint.dnf_reason != "sin combustible en pista"


def test_red_flag_bunches_field_cleanly_without_lap_desync_and_refreshes_tyres() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    circuit = _sample_circuit()
    # Find a deterministic seed that triggers a Red Flag with aggressive low-consistency drivers
    rf_result = None
    for seed in range(1, 200):
        teams = _sample_teams()
        for t in teams:
            for d in t.drivers:
                d.con = 15
        strats = {
            t.code: TeamStrategySheet(
                team_code=t.code,
                car_plans={
                    d.seat: CarPlan(d.seat, d.code, Compound.SOFT, PaceMode.ATTACK)
                    for d in t.race_drivers()
                },
            )
            for t in teams
        }
        res = simulate_grand_prix(teams, circuit, rules, strategies=strats, seed=seed)
        if any(e.event_type == "RED_FLAG" for e in res.events):
            rf_result = res
            break

    assert rf_result is not None
    rf_event = next(e for e in rf_result.events if e.event_type == "RED_FLAG")
    rf_snap = next(s for s in rf_result.lap_snapshots if s.lap == rf_event.lap)
    assert rf_snap.flag == "RED"
    running_frames = [c for c in rf_snap.cars if c.status == "RUNNING"]
    assert len(running_frames) >= 2
    # Every running car is bunched cleanly (no +90s lap desync!) and received fresh tyres
    assert max(c.gap_to_leader_s for c in running_frames) < 5.0
    assert all(c.tyre_wear == 0.0 and c.tyre_age == 0 for c in running_frames)


def test_team_order_hold_blocks_teammate_pass_and_pace_diff_is_signed() -> None:
    from f1ms_engine.models import QualifyingEntry, QualifyingResult, Weather
    from f1ms_engine.simulator import simulate_race_session

    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    circuit = _sample_circuit()
    circuit.laps = 12
    fer = _sample_teams()[0]
    # Make seat 1 (LEC) much slower than seat 2 (HAM), starting P1 and P2
    fer.drivers[0].pac = 55
    fer.drivers[0].def_rating = 55
    fer.drivers[1].pac = 98
    fer.drivers[1].ovt = 98

    qualy = QualifyingResult(
        session_name="Qualifying",
        weather=Weather.DRY,
        entries=[
            QualifyingEntry(1, 1, 0, "LEC", "Charles Leclerc", "FER", "#dc0000", 76.0, 76.0, 76.0, 76.0, 25.0, 26.0, 25.0, Compound.SOFT),
            QualifyingEntry(2, 2, 0, "HAM", "Lewis Hamilton", "FER", "#dc0000", 76.1, 76.1, 76.1, 76.1, 25.0, 26.1, 25.0, Compound.SOFT),
        ],
    )
    # With TEAM_ORDER Hold active from lap 1, faster teammate HAM stays behind LEC (no teammate pass)
    hold_strat = {
        "FER": TeamStrategySheet(
            team_code="FER",
            car_plans={
                1: CarPlan(1, "LEC", Compound.MEDIUM, PaceMode.STANDARD, ErsMode.NEUTRAL, EngineMode.STANDARD, 105.0),
                2: CarPlan(2, "HAM", Compound.MEDIUM, PaceMode.STANDARD, ErsMode.NEUTRAL, EngineMode.STANDARD, 105.0),
            },
            raw_orders=["IF LAP >= 1 THEN TEAM_ORDER Hold"],
        )
    }
    cls_hold, *_ = simulate_race_session([fer], circuit, rules, qualy, {"LEC": 90.0, "HAM": 90.0}, hold_strat, seed=77)
    assert cls_hold[0].driver_code == "LEC"

    # Negative PACE_DIFF (when leading car is faster than trailing car) must NOT trigger PACE_DIFF >= 0.4 Swap!
    fer.drivers[0].pac = 98
    fer.drivers[1].pac = 60
    swap_strat = {
        "FER": TeamStrategySheet(
            team_code="FER",
            car_plans={
                1: CarPlan(1, "LEC", Compound.MEDIUM, PaceMode.ATTACK, ErsMode.NEUTRAL, EngineMode.STANDARD, 105.0),
                2: CarPlan(2, "HAM", Compound.HARD, PaceMode.CONSERVE, ErsMode.NEUTRAL, EngineMode.STANDARD, 105.0),
            },
            raw_orders=["IF TEAMMATE_BEHIND == TRUE AND PACE_DIFF >= 0.4 THEN ONCE TEAM_ORDER Swap"],
        )
    }
    _, _, events_swap, *_ = simulate_race_session([fer], circuit, rules, qualy, {"LEC": 90.0, "HAM": 90.0}, swap_strat, seed=77)
    assert not any(e.event_type == "AST_ORDER" for e in events_swap)


def test_oval_200_lap_indianapolis_and_short_oval_simulation_realism() -> None:
    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)

    indy_oval = Circuit(
        id="indianapolis-oval",
        slug="indianapolis-oval",
        name="Indianapolis Motor Speedway (Oval · Indy 500)",
        country="USA",
        laps=200,
        lap_length_km=4.023,
        base_lap_time_s=40.2,
        pit_lane_loss_s=24.5,
        high_speed_weight=0.52,
        medium_speed_weight=0.06,
        low_speed_weight=0.02,
        power_weight=0.40,
        tyre_abrasion=1.18,
        overtaking_difficulty=0.28,
        rain_probability=0.0,
        sc_probability=0.72,
        drs_zones=0,
        ideal_setup=CarSetup(18, 16, 78, 82, 32),
        svg_points=[(200, 440), (800, 440), (880, 390), (880, 170), (800, 120), (200, 120), (120, 170), (120, 390)],
        fia_grade="Oval (F1 1950–1960 · IndyCar)",
        category="OVAL_NA",
        f1_years="1950–1960 (Indy 500 · Mundial F1)",
    )
    res_indy = simulate_grand_prix(_sample_teams(), indy_oval, rules, seed=500)
    assert len(res_indy.lap_snapshots) == 200
    finished_indy = [r for r in res_indy.race_classification if r.status == "FINISHED"]
    assert len(finished_indy) >= 4
    # No fuel-starvation DNF from 2-decimal fuel_burn_per_lap rounding on 200-lap ovals
    assert not any("combustible" in (r.dnf_reason or "").lower() for r in res_indy.race_classification)
    assert res_indy.fastest_lap_time_s is not None
    assert 35.0 <= res_indy.fastest_lap_time_s <= 46.0

    # Short 0.5-mile Canadian oval (16.2s lap, 200 laps) also maintains scaled lap times & fuel safety
    delaware = Circuit(
        id="delaware-speedway",
        slug="delaware-speedway",
        name="Delaware Speedway (Ontario)",
        country="Canada",
        laps=200,
        lap_length_km=0.805,
        base_lap_time_s=16.2,
        pit_lane_loss_s=18.5,
        high_speed_weight=0.20,
        medium_speed_weight=0.42,
        low_speed_weight=0.20,
        power_weight=0.18,
        tyre_abrasion=1.26,
        overtaking_difficulty=0.48,
        rain_probability=0.0,
        sc_probability=0.70,
        drs_zones=0,
        ideal_setup=CarSetup(72, 74, 58, 56, 56),
        svg_points=[(300, 415), (700, 415), (815, 355), (830, 280), (815, 205), (700, 145), (300, 145), (185, 205), (170, 280), (185, 355)],
        fia_grade="Half-Mile Oval",
        category="OVAL_NA",
        f1_years="Óvalo Canadá (Ontario)",
    )
    res_del = simulate_grand_prix(_sample_teams(), delaware, rules, seed=501)
    assert len(res_del.lap_snapshots) == 200
    assert not any("combustible" in (r.dnf_reason or "").lower() for r in res_del.race_classification)
    assert res_del.fastest_lap_time_s is not None
    assert 13.0 <= res_del.fastest_lap_time_s <= 21.0


def test_per_car_pu_wear_isolation_and_short_oval_qualifying_scaling() -> None:
    from f1ms_engine.qualifying import simulate_qualifying

    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    teams = _sample_teams()
    fer = teams[0]

    # Post-GP wear applies to both seats independently
    apply_post_gp_wear_and_recovery(fer)
    w1_before = fer.power_unit.wear_for_seat(1)["ice"]
    w2_before = fer.power_unit.wear_for_seat(2)["ice"]
    assert w1_before > 0.0 and w2_before > 0.0

    # Installing new ICE on Car #2 resets ONLY Car #2 wear & quota, leaving Car #1 untouched
    pen, _ = install_new_pu_component(fer, PowerUnitPart.ICE, rules, seat=2)
    assert pen == 0
    assert fer.power_unit.wear_for_seat(2)["ice"] == 0.0
    assert fer.power_unit.wear_for_seat(1)["ice"] == w1_before
    assert fer.power_unit.units_used_for_seat(2)["ice"] == 2
    assert fer.power_unit.units_used_for_seat(1)["ice"] == 1

    # Short 16.2s oval qualifying lap times remain proportionally scaled (no road-course delta distortion)
    short_oval = Circuit(
        id="delaware-speedway",
        slug="delaware-speedway",
        name="Delaware Speedway",
        country="Canada",
        laps=200,
        lap_length_km=0.805,
        base_lap_time_s=16.2,
        pit_lane_loss_s=18.5,
        high_speed_weight=0.20,
        medium_speed_weight=0.42,
        low_speed_weight=0.20,
        power_weight=0.18,
        tyre_abrasion=1.26,
        overtaking_difficulty=0.48,
        rain_probability=0.0,
        sc_probability=0.70,
        drs_zones=0,
        ideal_setup=CarSetup(72, 74, 58, 56, 56),
        svg_points=[(300, 415), (700, 415), (815, 355), (830, 280), (815, 205), (700, 145), (300, 145)],
        category="OVAL_NA",
    )
    qualy = simulate_qualifying(teams, short_oval, rules, {}, {}, seed=123)
    best_times = [e.best_time_s for e in qualy.entries]
    assert min(best_times) > short_oval.base_lap_time_s * 0.89
    assert max(best_times) - min(best_times) < 1.8


def test_hybrid_commentary_density_invariance_landmarks_and_qualy_purple_sectors() -> None:
    from f1ms_engine.models import CommentaryDensity

    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    monza = Circuit(
        id="monza",
        slug="monza",
        name="Autodromo Nazionale Monza",
        country="Italy",
        laps=53,
        lap_length_km=5.793,
        base_lap_time_s=81.2,
        pit_lane_loss_s=23.5,
        high_speed_weight=0.30,
        medium_speed_weight=0.14,
        low_speed_weight=0.14,
        power_weight=0.42,
        tyre_abrasion=0.92,
        overtaking_difficulty=0.30,
        rain_probability=0.0,
        sc_probability=0.35,
        drs_zones=2,
        ideal_setup=CarSetup(22, 20, 62, 66, 60),
        svg_points=[(140, 470), (620, 470), (870, 300), (460, 160), (170, 300), (130, 360), (135, 420)],
        sector_landmarks=(
            "la frenada de la chicane de Rettifilo y la Curva Grande",
            "la Variante della Roggia y las dos curvas de Lesmo",
            "la Variante Ascari y la Parabólica (Curva Alboreto)",
        ),
    )

    res_bal = simulate_grand_prix(
        _sample_teams(), monza, rules, seed=909, commentary_density=CommentaryDensity.BALANCED
    )
    res_exh = simulate_grand_prix(
        _sample_teams(), monza, rules, seed=909, commentary_density=CommentaryDensity.EXHAUSTIVE
    )

    # Commentary density MUST NEVER change physical race results (independent RNG invariant!)
    assert [(r.driver_code, r.total_time_s, r.points) for r in res_bal.race_classification] == [
        (r.driver_code, r.total_time_s, r.points) for r in res_exh.race_classification
    ]
    assert len(res_exh.events) >= len(res_bal.events)

    # Qualifying technical purple-sector telemetry uses Monza's real corner names
    q_txt = "\n".join(res_bal.qualifying.commentary)
    assert "PÚRPURA" in q_txt
    assert "Rettifilo" in q_txt and "Lesmo" in q_txt and "Parabólica" in q_txt

    # Classic .txt report renders cleanly with new journalistic format and selected density label
    assert "CRÓNICA Y TELEMETRÍA DE CLASIFICACIÓN" in res_bal.txt_report
    assert "Crónica: EQUILIBRADA" in res_bal.txt_report
    assert "Crónica: EXHAUSTIVA" in res_exh.txt_report
    assert "Orden AST en boxes" not in res_bal.txt_report
    assert "EscuderíaMejor Vuelta" not in res_bal.txt_report


def test_wave3_rd_lead_time_delivery_dynamic_pu_wear_lapped_cars_and_varied_chronicle() -> None:
    from f1ms_engine.r_and_d import deliver_pending_upgrades

    rules = ChampionshipRules.for_era(EraPreset.F1_2024_2026)
    teams = _sample_teams()
    fer = teams[0]
    floor_before = fer.car.floor
    spec_before = fer.car.spec_versions["floor"]

    # 1. R&D lead-time pipeline: DESIGN queues PendingUpgrade until gps_required GPs elapse
    out = execute_development_project(
        fer,
        DevelopmentProjectRequest("CAR", PartType.FLOOR.value, ProjectKind.DESIGN, 8, atr_hours=10),
        rules,
    )
    assert out.accepted and out.pending_delivery is True and out.gps_required >= 1
    assert len(fer.pending_upgrades) == 1
    assert fer.car.floor == floor_before
    assert fer.car.spec_versions["floor"] == spec_before

    delivered_msgs: list[str] = []
    for _ in range(out.gps_required):
        delivered_msgs.extend(deliver_pending_upgrades(fer))
    assert len(fer.pending_upgrades) == 0
    assert len(delivered_msgs) == 1
    assert fer.car.floor > floor_before
    assert fer.car.spec_versions["floor"] == spec_before + 1

    # 2. Dynamic per-car PU wear: Car #1 Push full distance wears significantly more than Car #2 Safe/DNF
    apply_post_gp_wear_and_recovery(fer, seat_wear_factors={1: 1.35, 2: 0.35})
    assert fer.power_unit.wear_for_seat(1)["ice"] > fer.power_unit.wear_for_seat(2)["ice"] * 2.5

    # 3. Lapped cars (+1 Vuelta / +N Vueltas) on short high-lap oval with pace spread
    teams_spread = _sample_teams()
    # Make AST much slower so it finishes at least 1 lap down on a 120-lap short oval
    teams_spread[2].car.floor = 40.0
    teams_spread[2].car.front_wing = 40.0
    teams_spread[2].car.rear_wing = 40.0
    teams_spread[2].power_unit.ice = 45.0
    for d in teams_spread[2].drivers:
        d.pac = 55
        d.qua = 55

    short_oval = Circuit(
        id="bristol-short",
        slug="bristol-short",
        name="Bristol Short Oval",
        country="USA",
        laps=120,
        lap_length_km=0.858,
        base_lap_time_s=17.5,
        pit_lane_loss_s=18.0,
        high_speed_weight=0.25,
        medium_speed_weight=0.45,
        low_speed_weight=0.10,
        power_weight=0.20,
        tyre_abrasion=1.10,
        overtaking_difficulty=0.40,
        rain_probability=0.0,
        sc_probability=0.0,
        drs_zones=0,
        ideal_setup=CarSetup(65, 65, 60, 55, 55),
        svg_points=[(260, 420), (740, 420), (840, 280), (740, 140), (260, 140), (160, 280)],
        sector_landmarks=("las curvas 1 y 2 peraltadas", "la recta opuesta", "las curvas 3 y 4"),
    )
    res_oval = simulate_grand_prix(teams_spread, short_oval, rules, seed=314)
    lapped_finishers = [r for r in res_oval.race_classification if r.status == "FINISHED" and r.laps_down > 0]
    assert len(lapped_finishers) >= 1
    assert all(r.laps_completed == short_oval.laps - r.laps_down for r in lapped_finishers)
    assert ("+1 Vuelta" in res_oval.txt_report) or ("Vueltas" in res_oval.txt_report)

    # 4. Varied editorial chronicle is deterministic per seed & embeds real circuit landmarks
    res_oval_repeat = simulate_grand_prix(teams_spread, short_oval, rules, seed=314)
    assert res_oval.editorial_chronicle == res_oval_repeat.editorial_chronicle
    chronicle_text = " ".join(s["body"] for s in res_oval.editorial_chronicle["sections"])
    assert "curvas 1 y 2 peraltadas" in chronicle_text or "recta opuesta" in chronicle_text

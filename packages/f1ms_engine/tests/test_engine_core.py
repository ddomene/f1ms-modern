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

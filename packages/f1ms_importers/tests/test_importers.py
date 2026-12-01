"""Tests for F1MS circuits catalog, offline/Jolpica season presets, and .txt / *str.txt codecs."""

from __future__ import annotations

from f1ms_engine.models import (
    CarPlan,
    CarSetup,
    Compound,
    EngineMode,
    ErsMode,
    PaceMode,
    TeamStrategySheet,
)
from f1ms_importers import (
    CIRCUITS_CATALOG,
    export_strategy_txt,
    export_team_txt,
    get_circuit,
    get_offline_season_preset,
    match_circuit_by_name,
    parse_strategy_txt,
    parse_team_txt,
)


def test_circuits_catalog_completeness_and_svg_layouts() -> None:
    assert len(CIRCUITS_CATALOG) >= 24
    monaco = get_circuit("monaco")
    monza = get_circuit("monza")
    assert monaco is not None and monza is not None
    assert monaco.overtaking_difficulty > monza.overtaking_difficulty
    assert monaco.ideal_setup.front_wing_angle > monza.ideal_setup.front_wing_angle
    for c in CIRCUITS_CATALOG:
        assert len(c.svg_points) >= 7
    assert match_circuit_by_name("Autodromo Nazionale di Monza", "Italy").slug == "monza"
    assert match_circuit_by_name("Circuit de Spa-Francorchamps", "Belgium").slug == "spa"


def test_offline_season_presets_modern_and_historical() -> None:
    modern = get_offline_season_preset(2025)
    assert len(modern.teams) == 10
    assert len(modern.calendar) == 24
    assert any(t.power_unit.is_works_manufacturer for t in modern.teams)
    assert any(not t.power_unit.is_works_manufacturer for t in modern.teams)

    v10 = get_offline_season_preset(2005)
    assert v10.era.value == "F1_2000s"
    assert any(d.code == "ALO" for t in v10.teams for d in t.drivers)

    era98 = get_offline_season_preset(1998)
    assert era98.era.value == "F1_1990s"


def test_team_roster_txt_roundtrip() -> None:
    preset = get_offline_season_preset(2025)
    fer = next(t for t in preset.teams if t.code == "FER")
    txt = export_team_txt(fer)
    report = parse_team_txt(txt)
    assert report.valid
    assert report.parsed_team is not None
    assert report.parsed_team.code == "FER"
    assert len(report.parsed_team.race_drivers()) == 2
    assert report.parsed_team.power_unit.is_works_manufacturer is True


def test_strategy_txt_roundtrip_and_errors() -> None:
    sheet = TeamStrategySheet(
        team_code="FER",
        car_plans={
            1: CarPlan(1, "LEC", Compound.MEDIUM, PaceMode.PUSH, ErsMode.NEUTRAL, EngineMode.STANDARD, 102.0, CarSetup(70, 72, 55, 60, 50)),
            2: CarPlan(2, "HAM", Compound.SOFT, PaceMode.STANDARD, ErsMode.HARVEST, EngineMode.STANDARD, 102.0, CarSetup(68, 70, 54, 58, 52)),
        },
        raw_orders=[
            "IF SAFETY_CAR == TRUE AND LAP >= 15 THEN ONCE PIT CAR 1 Hard",
            "IF WEATHER == WET THEN PIT CAR 2 Inter",
        ],
    )
    txt = export_strategy_txt(sheet)
    parsed = parse_strategy_txt(txt)
    assert parsed.valid and parsed.sheet is not None
    assert parsed.sheet.team_code == "FER"
    assert parsed.sheet.car_plans[1].setup.front_wing_angle == 70
    assert len(parsed.sheet.raw_orders) == 2

    bad = parse_strategy_txt("TEAM FER\nCAR 1 LEC | SETUP 10,20\nIF BROKEN")
    assert not bad.valid and len(bad.errors) >= 2


def test_circuit_fallback_determinism_across_pythonhashseed() -> None:
    import os
    import subprocess
    import sys

    snippet = (
        "from f1ms_importers import match_circuit_by_name; "
        "print(match_circuit_by_name('Unknown Vintage Oval GP', 'Nowhere').slug)"
    )
    slugs = []
    for hash_seed in ("7", "424242"):
        env = {**os.environ, "PYTHONHASHSEED": hash_seed}
        proc = subprocess.run(
            [sys.executable, "-c", snippet],
            capture_output=True,
            text=True,
            check=True,
            env=env,
        )
        slugs.append(proc.stdout.strip())
    assert slugs[0] == slugs[1]


def test_roster_txt_rejects_malformed_numbers_missing_c2_and_preserves_staff() -> None:
    preset = get_offline_season_preset(2025)
    fer = next(t for t in preset.teams if t.code == "FER")
    txt = export_team_txt(fer)
    rep = parse_team_txt(txt)
    assert rep.valid and rep.parsed_team is not None
    # Staff names and Pit Crew stop time survive .txt round-trip
    assert rep.parsed_team.technical_chief.name == fer.technical_chief.name
    assert rep.parsed_team.head_of_aero.name == fer.head_of_aero.name
    assert rep.parsed_team.sporting_director.name == fer.sporting_director.name
    assert rep.parsed_team.race_engineers[0].name == fer.race_engineers[0].name
    assert abs(rep.parsed_team.pit_crew.base_stop_time_s - fer.pit_crew.base_stop_time_s) < 0.02

    # Malformed numeric fields return clean validation errors instead of raising ValueError
    malformed = (
        "TEAM BAD | Bad Team | COLOR #ff0000 | BUDGET NOTANUM\n"
        "PU Ferrari | WORKS YES | ICE ABC TURBO 80 ERS 80 GBX 80 REL 80\n"
        "CAR FW NOPE RW 80 FLR 80 SPD 80 CHS 80 SUS 80\n"
        "C1 DRV1 Driver One 1 ESP 25 80 80 80 80 80 80 80 80 80\n"
        "C1 DRV2 Driver Two 2 ESP 25 80 80 80 80 80 80 80 80 80\n"
    )
    bad_rep = parse_team_txt(malformed)
    assert not bad_rep.valid and bad_rep.parsed_team is None
    assert len(bad_rep.errors) >= 4  # BUDGET, ICE, FW, and missing C2 (two C1s)

    # Out-of-range ratings and budget are safely clamped
    extreme = (
        "TEAM CLM | Clamped Team | COLOR #123456 | BUDGET 999999999999\n"
        "PU Test | WORKS YES | ICE 999 TURBO 80 ERS 80 GBX 80 REL 80\n"
        "CAR FW 999 RW 10 FLR 80 SPD 80 CHS 80 SUS 80\n"
        "C1 ONE Driver One 1 ESP 25 500 80 80 80 80 80 80 80 80\n"
        "C2 TWO Driver Two 2 ESP 25 80 80 80 80 80 80 80 80 80\n"
    )
    clamped = parse_team_txt(extreme)
    assert clamped.valid and clamped.parsed_team is not None
    assert clamped.parsed_team.budget_usd == 500_000_000
    assert clamped.parsed_team.car.front_wing == 100.0
    assert clamped.parsed_team.car.rear_wing == 20.0
    assert clamped.parsed_team.drivers[0].qua == 99


def test_expanded_64_circuits_2000_2026_grade1_and_north_american_ovals() -> None:
    assert len(CIRCUITS_CATALOG) == 64
    slugs = [c.slug for c in CIRCUITS_CATALOG]
    assert len(set(slugs)) == 64

    valid_categories = {"F1_CURRENT", "F1_2000_2025", "GRADE_1_NON_F1", "OVAL_NA"}
    ovals = [c for c in CIRCUITS_CATALOG if c.category == "OVAL_NA"]
    assert len(ovals) == 14
    assert sum(1 for c in ovals if c.country == "USA") == 11
    assert sum(1 for c in ovals if c.country == "Canada") == 3

    for c in CIRCUITS_CATALOG:
        assert c.category in valid_categories
        if c.category == "OVAL_NA":
            assert c.drs_zones == 0
            assert c.rain_probability == 0.0
            assert c.country in {"USA", "Canada"}
        else:
            assert "Grade 1" in c.fia_grade
        assert c.f1_years
        assert len(c.sector_landmarks) == 3
        assert all(isinstance(lm, str) and len(lm) >= 8 for lm in c.sector_landmarks)
        assert c.sector_landmarks[0] != "el primer sector"
        w_sum = c.high_speed_weight + c.medium_speed_weight + c.low_speed_weight + c.power_weight
        assert abs(w_sum - 1.0) < 0.001, f"{c.slug} weights sum to {w_sum}"
        assert len(c.svg_points) >= 7
        for x, y in c.svg_points:
            assert 0 <= x <= 1000 and 0 <= y <= 560

    # Verify all missing 2000-2026 F1 circuits, FIA Grade 1 non-F1 circuits, and USA/Canada ovals match accurately
    expected_matches = [
        ("Madring IFEMA Madrid", "Spain", "madring"),
        ("Nürburgring Eifel GP", "Germany", "nurburgring"),
        ("Circuit de Nevers Magny-Cours", "France", "magny-cours"),
        ("Indianapolis Motor Speedway", "USA", "indianapolis"),
        ("Indianapolis 500", "USA", "indianapolis-oval"),
        ("Indianapolis Oval Brickyard", "USA", "indianapolis-oval"),
        ("Daytona International Speedway", "USA", "daytona-oval"),
        ("Talladega Superspeedway", "USA", "talladega"),
        ("Pocono Raceway", "USA", "pocono"),
        ("Michigan International Speedway", "USA", "michigan"),
        ("Texas Motor Speedway", "USA", "texas-oval"),
        ("Homestead-Miami Speedway", "USA", "homestead"),
        ("World Wide Technology Raceway Gateway", "USA", "gateway"),
        ("Milwaukee Mile", "USA", "milwaukee"),
        ("Phoenix Raceway", "USA", "phoenix-oval"),
        ("Iowa Speedway", "USA", "iowa"),
        ("Sanair Super Speedway", "Canada", "sanair"),
        ("Jukasa Motor Speedway Cayuga", "Canada", "jukasa"),
        ("Delaware Speedway", "Canada", "delaware-speedway"),
        ("Istanbul Park", "Turkey", "istanbul"),
        ("Fuji Speedway", "Japan", "fuji"),
        ("Valencia Street Circuit", "Spain", "valencia-street"),
        ("Korea International Circuit Yeongam", "South Korea", "yeongam"),
        ("Buddh International Circuit", "India", "buddh"),
        ("Sochi Autodrom", "Russia", "sochi"),
        ("Circuit Paul Ricard Le Castellet", "France", "paul-ricard"),
        ("Autodromo Internazionale del Mugello", "Italy", "mugello"),
        ("Autódromo Internacional do Algarve Portimão", "Portugal", "portimao"),
        ("Bahrain Outer Sakhir GP", "Bahrain", "sakhir-outer"),
        ("MotorLand Aragón Alcañiz", "Spain", "motorland-aragon"),
        ("Chang International Circuit Buriram", "Thailand", "buriram"),
        ("Kuwait Motor Town", "Kuwait", "kuwait"),
        ("Dubai Autodrome", "UAE", "dubai"),
        ("Igora Drive", "Russia", "igora-drive"),
        ("Moscow Raceway", "Russia", "moscow-raceway"),
        ("Hanoi Street Circuit", "Vietnam", "hanoi"),
        ("Pista di Fiorano", "Italy", "fiorano"),
        ("Circuito de Jerez", "Spain", "jerez"),
        ("Autódromo do Estoril", "Portugal", "estoril"),
    ]
    for name, country, expected_slug in expected_matches:
        assert match_circuit_by_name(name, country).slug == expected_slug

    # Verify 2026 offline preset swaps Imola -> Madring and 2005 preset includes full 19 races
    p2026 = get_offline_season_preset(2026)
    slugs_2026 = {ev["circuit_slug"] for ev in p2026.calendar}
    assert len(p2026.calendar) == 24
    assert "madring" in slugs_2026 and "imola" not in slugs_2026

    p2005 = get_offline_season_preset(2005)
    slugs_2005 = {ev["circuit_slug"] for ev in p2005.calendar}
    assert len(p2005.calendar) == 19
    assert {"nurburgring", "magny-cours", "indianapolis", "istanbul"}.issubset(slugs_2005)

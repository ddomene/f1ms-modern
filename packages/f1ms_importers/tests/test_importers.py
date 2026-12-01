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

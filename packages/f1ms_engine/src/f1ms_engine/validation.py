"""Regulatory validation and Auto-Fix for *str.txt strategy sheets."""

from __future__ import annotations

from dataclasses import dataclass, field

from f1ms_engine.models import (
    CarPlan,
    CarSetup,
    ChampionshipRules,
    Circuit,
    Compound,
    EngineMode,
    ErsMode,
    PaceMode,
    Team,
    TeamStrategySheet,
)
from f1ms_engine.orders import OrderSyntaxError, compile_orders


@dataclass(slots=True)
class StrategyValidationResult:
    team_code: str
    status: str  # OK | ERRORS | KO
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_strategy_sheet(
    team: Team,
    sheet: TeamStrategySheet | None,
    rules: ChampionshipRules,
) -> StrategyValidationResult:
    """Validate a team's strategy sheet against FIA rules and AST grammar."""
    if sheet is None:
        return StrategyValidationResult(
            team_code=team.code,
            status="KO",
            errors=["No se ha enviado ninguna hoja de estrategia (*str.txt) para este GP."],
        )

    errors: list[str] = []
    warnings: list[str] = []

    race_drivers = team.race_drivers()
    if len(race_drivers) < 2:
        errors.append("La escudería no tiene 2 pilotos titulares asignados.")

    for drv in race_drivers:
        plan = sheet.car_plans.get(drv.seat)
        if plan is None:
            errors.append(f"Falta configuración de estrategia para el coche #{drv.seat} ({drv.code}).")
            continue
        if not (10.0 <= plan.fuel_load_kg <= 120.0):
            errors.append(f"Coche #{drv.seat}: combustible {plan.fuel_load_kg}kg fuera de rango (10–120kg).")
        if not rules.refueling_enabled and plan.fuel_load_kg < 80.0:
            warnings.append(
                f"Coche #{drv.seat}: sin repostaje reglamentario, {plan.fuel_load_kg}kg puede ser insuficiente."
            )
        for k, v in plan.setup.as_dict().items():
            if not (0 <= v <= 100):
                errors.append(f"Coche #{drv.seat}: parámetro de setup {k}={v} fuera de 0–100.")

    # Validate AST orders (count cap + syntax/depth)
    active_orders = [ln.strip() for ln in sheet.raw_orders if ln.strip() and not ln.strip().startswith("#")]
    try:
        compile_orders(active_orders)
    except OrderSyntaxError as exc:
        # Collect per-line diagnostics when possible
        per_line_found = False
        for idx, line in enumerate(sheet.raw_orders, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            try:
                compile_orders([stripped])
            except OrderSyntaxError as line_exc:
                errors.append(f"Orden línea {idx}: {line_exc}")
                per_line_found = True
        if not per_line_found:
            errors.append(str(exc))

    # Reject tampered negative grid penalties
    for seat_k, pen_v in sheet.grid_penalties.items():
        if int(pen_v) < 0:
            errors.append(f"Coche #{seat_k}: sanción en parrilla negativa no permitida ({pen_v}).")

    # Check PU quotas warnings
    for comp, quota in rules.pu_quotas.items():
        used = team.power_unit.units_used.get(comp, 1)
        if used > quota:
            warnings.append(
                f"Componente {comp.upper()} supera cupo ({used}/{quota}): conllevará sanción en parrilla."
            )

    status = "OK" if not errors else "ERRORS"
    return StrategyValidationResult(team_code=team.code, status=status, errors=errors, warnings=warnings)


def generate_default_strategy_sheet(
    team: Team,
    circuit: Circuit,
    rules: ChampionshipRules,
) -> TeamStrategySheet:
    """Generate a valid regulation default *str.txt strategy sheet for KO/no-show teams."""
    drivers = team.race_drivers()
    plans: dict[int, CarPlan] = {}
    fuel = 65.0 if rules.refueling_enabled else 105.0
    for idx, drv in enumerate(drivers):
        plans[drv.seat] = CarPlan(
            seat=drv.seat,
            driver_code=drv.code,
            start_compound=Compound.MEDIUM if idx == 0 else Compound.SOFT,
            pace=PaceMode.STANDARD,
            ers=ErsMode.NEUTRAL,
            engine=EngineMode.STANDARD,
            fuel_load_kg=fuel,
            setup=CarSetup(
                front_wing_angle=circuit.ideal_setup.front_wing_angle,
                rear_wing_angle=circuit.ideal_setup.rear_wing_angle,
                camber_stability=circuit.ideal_setup.camber_stability,
                suspension_height=circuit.ideal_setup.suspension_height,
                differential_brakes=circuit.ideal_setup.differential_brakes,
            ),
        )

    orders = [
        "IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 1 Inter",
        "IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 2 Inter",
        "IF SAFETY_CAR == TRUE AND LAP >= 12 AND TYRE_WEAR >= 38 THEN ONCE PIT CAR 1 Hard",
        "IF SAFETY_CAR == TRUE AND LAP >= 12 AND TYRE_WEAR >= 38 THEN ONCE PIT CAR 2 Hard",
        "IF TYRE_WEAR >= 70 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 1 Hard",
        "IF TYRE_WEAR >= 70 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 2 Medium",
    ]
    return TeamStrategySheet(team_code=team.code, car_plans=plans, raw_orders=orders)


def autofix_strategy_sheet(
    team: Team,
    sheet: TeamStrategySheet,
    circuit: Circuit,
    rules: ChampionshipRules,
) -> TeamStrategySheet:
    """Repair invalid setups, missing seats, fuel ranges, and drop malformed AST lines."""
    default = generate_default_strategy_sheet(team, circuit, rules)
    fixed_plans: dict[int, CarPlan] = {}
    for drv in team.race_drivers():
        plan = sheet.car_plans.get(drv.seat) or default.car_plans[drv.seat]
        min_fuel = 35.0 if rules.refueling_enabled else 95.0
        fixed_plans[drv.seat] = CarPlan(
            seat=drv.seat,
            driver_code=drv.code,
            start_compound=plan.start_compound,
            pace=plan.pace,
            ers=plan.ers,
            engine=plan.engine,
            fuel_load_kg=max(min_fuel, min(115.0, plan.fuel_load_kg)),
            setup=plan.setup.clamped(),
        )

    valid_orders: list[str] = []
    for line in sheet.raw_orders:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            compile_orders([stripped])
            valid_orders.append(stripped)
        except OrderSyntaxError:
            continue

    if not valid_orders:
        valid_orders = default.raw_orders

    return TeamStrategySheet(
        team_code=team.code,
        car_plans=fixed_plans,
        raw_orders=valid_orders,
        grid_penalties=dict(sheet.grid_penalties),
    )

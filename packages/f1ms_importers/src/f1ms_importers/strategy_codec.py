"""Bidirectional *str.txt strategy sheet parser and exporter with AST diagnostics."""

from __future__ import annotations

from dataclasses import dataclass, field

from f1ms_engine.models import (
    CarPlan,
    CarSetup,
    Compound,
    EngineMode,
    ErsMode,
    PaceMode,
    TeamStrategySheet,
)
from f1ms_engine.orders import OrderSyntaxError, compile_orders


@dataclass(slots=True)
class StrategyParseReport:
    valid: bool
    sheet: TeamStrategySheet | None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def export_strategy_txt(sheet: TeamStrategySheet) -> str:
    """Serialize a TeamStrategySheet to clean *str.txt format."""
    lines = [f"TEAM {sheet.team_code}"]
    for seat in sorted(sheet.car_plans):
        p = sheet.car_plans[seat]
        s = p.setup
        lines.append(
            f"CAR {seat} {p.driver_code} | START_TYRE {p.start_compound.value} "
            f"| PACE {p.pace.value} | ERS {p.ers.value} | ENGINE {p.engine.value} "
            f"| FUEL {p.fuel_load_kg:.1f} "
            f"| SETUP {s.front_wing_angle},{s.rear_wing_angle},{s.camber_stability},{s.suspension_height},{s.differential_brakes}"
        )
    if sheet.raw_orders:
        lines.append("")
        lines.append("# Órdenes condicionales AST (Muro de Boxes)")
        lines.extend(sheet.raw_orders)
    return "\n".join(lines)


def parse_strategy_txt(raw_text: str) -> StrategyParseReport:
    """Parse a *str.txt strategy file and compile every AST order line."""
    errors: list[str] = []
    warnings: list[str] = []
    team_code = ""
    plans: dict[int, CarPlan] = {}
    orders: list[str] = []

    comp_map = {c.value.upper(): c for c in Compound}
    pace_map = {p.value.upper(): p for p in PaceMode}
    ers_map = {e.value.upper(): e for e in ErsMode}
    eng_map = {e.value.upper(): e for e in EngineMode}

    for lineno, raw in enumerate(raw_text.splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        if s.upper().startswith("TEAM "):
            team_code = s[5:].strip().upper()
        elif s.upper().startswith("CAR "):
            segments = [seg.strip() for seg in s.split("|")]
            head = segments[0].split()
            if len(head) < 3 or head[1] not in ("1", "2"):
                errors.append(f"Línea {lineno}: cabecera CAR inválida ('{segments[0]}').")
                continue
            seat = int(head[1])
            dcode = head[2].upper()
            plan = CarPlan(seat=seat, driver_code=dcode)
            for seg in segments[1:]:
                toks = seg.split()
                if len(toks) < 2:
                    continue
                key, val = toks[0].upper(), toks[1]
                if key == "START_TYRE":
                    if val.upper() not in comp_map:
                        errors.append(f"Línea {lineno}: compuesto '{val}' inválido.")
                    else:
                        plan.start_compound = comp_map[val.upper()]
                elif key == "PACE":
                    if val.upper() not in pace_map:
                        errors.append(f"Línea {lineno}: PACE '{val}' inválido.")
                    else:
                        plan.pace = pace_map[val.upper()]
                elif key == "ERS":
                    if val.upper() not in ers_map:
                        errors.append(f"Línea {lineno}: ERS '{val}' inválido.")
                    else:
                        plan.ers = ers_map[val.upper()]
                elif key == "ENGINE":
                    if val.upper() not in eng_map:
                        errors.append(f"Línea {lineno}: ENGINE '{val}' inválido.")
                    else:
                        plan.engine = eng_map[val.upper()]
                elif key == "FUEL":
                    try:
                        plan.fuel_load_kg = float(val)
                    except ValueError:
                        errors.append(f"Línea {lineno}: FUEL inválido '{val}'.")
                elif key == "SETUP":
                    nums = [x.strip() for x in val.split(",")]
                    if len(nums) != 5:
                        errors.append(f"Línea {lineno}: SETUP requiere exactamente 5 valores (0–100).")
                    else:
                        try:
                            plan.setup = CarSetup(*[int(x) for x in nums])
                        except ValueError:
                            errors.append(f"Línea {lineno}: valores de SETUP no enteros.")
            plans[seat] = plan
        elif s.upper().startswith("IF "):
            try:
                compile_orders([s])
                orders.append(s)
            except OrderSyntaxError as exc:
                errors.append(f"Línea {lineno}: {exc}")
        else:
            warnings.append(f"Línea {lineno} ignorada: '{s}'")

    if not team_code:
        errors.append("Falta cabecera 'TEAM <CODIGO>'.")
    if not plans:
        errors.append("No se encontraron bloques 'CAR 1/2'.")

    sheet = (
        TeamStrategySheet(
            team_code=team_code,
            car_plans=plans,
            raw_orders=orders,
            raw_text=raw_text,
        )
        if not errors
        else None
    )
    return StrategyParseReport(valid=not errors, sheet=sheet, errors=errors, warnings=warnings)

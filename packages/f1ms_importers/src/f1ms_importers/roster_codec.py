"""Classic fixed-column .txt roster/team exporter and dry-run importer for F1MS Modern."""

from __future__ import annotations

from dataclasses import dataclass, field

from f1ms_engine.models import CarSpec, Driver, PowerUnitSpec, Team


@dataclass(slots=True)
class RosterDryRunResult:
    valid: bool
    team_code: str
    team_name: str
    drivers_detected: int
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    parsed_team: Team | None = None


def export_team_txt(team: Team) -> str:
    """Export complete F1 team (drivers, 7 staff roles, 6 car parts, 4 PU parts) to fixed-column .txt."""
    lines = [
        f"# F1MS MODERN TEAM ROSTER ({team.code})",
        f"TEAM {team.code} | {team.name} | COLOR {team.primary_color} | BUDGET {team.budget_usd}",
        f"PU {team.power_unit.supplier_name} | WORKS {'YES' if team.power_unit.is_works_manufacturer else 'NO'} "
        f"| ICE {team.power_unit.ice:.1f} TURBO {team.power_unit.turbo:.1f} ERS {team.power_unit.ers:.1f} "
        f"GBX {team.power_unit.gearbox:.1f} REL {team.power_unit.reliability:.1f}",
        f"CAR FW {team.car.front_wing:.1f} RW {team.car.rear_wing:.1f} FLR {team.car.floor:.1f} "
        f"SPD {team.car.sidepods:.1f} CHS {team.car.chassis:.1f} SUS {team.car.suspension:.1f}",
        "",
        "STAFF",
        f"TECHNICAL_CHIEF   | {team.technical_chief.name:<22} | OVR {team.technical_chief.overall:.1f}",
        f"HEAD_OF_AERO      | {team.head_of_aero.name:<22} | OVR {team.head_of_aero.overall:.1f}",
        f"SPORTING_DIRECTOR | {team.sporting_director.name:<22} | OVR {team.sporting_director.overall:.1f}",
    ]
    for re_eng in team.race_engineers:
        lines.append(
            f"RACE_ENGINEER_{re_eng.assigned_seat}   | {re_eng.name:<22} | OVR {re_eng.overall:.1f} | AFF {re_eng.driver_affinity:.0f}"
        )
    lines.append(
        f"PIT_CREW          | Base {team.pit_crew.base_stop_time_s:.2f}s | Err {team.pit_crew.error_rate*100:.1f}% | Fat {team.pit_crew.fatigue:.0f}%"
    )
    lines.extend(
        [
            "",
            f"{'Seat':<5}{'Code':<6}{'Name':<22}{'Num':<5}{'Nat':<5}{'Age':<5}{'Qua':<5}{'Pac':<5}{'Ovt':<5}{'Def':<5}{'Tyr':<5}{'Wet':<5}{'Str':<5}{'Con':<5}{'Fbk':<5}",
            "-" * 96,
        ]
    )
    for d in sorted(team.drivers, key=lambda x: (0 if x.seat == 1 else (1 if x.seat == 2 else 2), x.name)):
        seat_lbl = f"C{d.seat}" if d.seat in (1, 2) else "RES"
        lines.append(
            f"{seat_lbl:<5}{d.code:<6}{d.name[:21]:<22}{d.number:<5}{d.nationality:<5}{d.age:<5}"
            f"{d.qua:<5}{d.pac:<5}{d.ovt:<5}{d.def_rating:<5}{d.tyr:<5}{d.wet:<5}{d.str_start:<5}{d.con:<5}{d.fbk:<5}"
        )
    return "\n".join(lines)


def parse_team_txt(raw_text: str) -> RosterDryRunResult:
    """Parse a fixed-column F1MS .txt roster file with full dry-run diagnostics."""
    errors: list[str] = []
    warnings: list[str] = []
    team_code = "F1T"
    team_name = "Imported F1 Team"
    color = "#e10600"
    budget = 45_000_000
    car = CarSpec()
    pu = PowerUnitSpec()
    drivers: list[Driver] = []

    for line in raw_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith("Seat ") or s == "STAFF":
            continue
        if s.startswith("TEAM "):
            parts = [p.strip() for p in s[5:].split("|")]
            if len(parts) >= 2:
                team_code = parts[0][:4].upper()
                team_name = parts[1]
            for p in parts[2:]:
                if p.startswith("COLOR "):
                    color = p[6:].strip()
                elif p.startswith("BUDGET "):
                    budget = int(p[7:].strip())
        elif s.startswith("PU "):
            parts = [p.strip() for p in s[3:].split("|")]
            if parts:
                pu.supplier_name = parts[0]
            for p in parts[1:]:
                if p.startswith("WORKS "):
                    pu.is_works_manufacturer = p[6:].strip().upper() in ("YES", "TRUE", "1")
                else:
                    toks = p.split()
                    kv = dict(zip(toks[0::2], toks[1::2], strict=False))
                    if "ICE" in kv:
                        pu.ice = float(kv["ICE"])
                    if "TURBO" in kv:
                        pu.turbo = float(kv["TURBO"])
                    if "ERS" in kv:
                        pu.ers = float(kv["ERS"])
                    if "GBX" in kv:
                        pu.gearbox = float(kv["GBX"])
                    if "REL" in kv:
                        pu.reliability = float(kv["REL"])
        elif s.startswith("CAR "):
            toks = s[4:].split()
            kv = dict(zip(toks[0::2], toks[1::2], strict=False))
            if "FW" in kv:
                car.front_wing = float(kv["FW"])
            if "RW" in kv:
                car.rear_wing = float(kv["RW"])
            if "FLR" in kv:
                car.floor = float(kv["FLR"])
            if "SPD" in kv:
                car.sidepods = float(kv["SPD"])
            if "CHS" in kv:
                car.chassis = float(kv["CHS"])
            if "SUS" in kv:
                car.suspension = float(kv["SUS"])
        elif s.startswith(("C1 ", "C2 ", "RES ")):
            toks = s.split()
            if len(toks) < 15:
                warnings.append(f"Línea de piloto incompleta ignorada: {s}")
                continue
            seat = 1 if toks[0] == "C1" else (2 if toks[0] == "C2" else 0)
            code = toks[1][:3].upper()
            # Tail has 12 numeric/short columns: Num Nat Age Qua Pac Ovt Def Tyr Wet Str Con Fbk
            tail = toks[-12:]
            name = " ".join(toks[2:-12]) or code
            try:
                drivers.append(
                    Driver(
                        id=f"{team_code.lower()}-{code.lower()}",
                        code=code,
                        name=name,
                        number=int(tail[0]),
                        nationality=tail[1][:3].upper(),
                        age=int(tail[2]),
                        seat=seat,
                        qua=int(tail[3]),
                        pac=int(tail[4]),
                        ovt=int(tail[5]),
                        def_rating=int(tail[6]),
                        tyr=int(tail[7]),
                        wet=int(tail[8]),
                        str_start=int(tail[9]),
                        con=int(tail[10]),
                        fbk=int(tail[11]),
                    )
                )
            except ValueError as exc:
                errors.append(f"Error numérico en piloto '{s}': {exc}")

    if len([d for d in drivers if d.seat in (1, 2)]) < 2:
        errors.append("Se requieren al menos 2 pilotos titulares (C1 y C2) en el archivo .txt.")

    parsed = (
        Team(
            id=f"team-{team_code.lower()}",
            code=team_code,
            name=team_name,
            primary_color=color,
            budget_usd=budget,
            drivers=drivers,
            car=car,
            power_unit=pu,
        )
        if not errors
        else None
    )
    return RosterDryRunResult(
        valid=not errors,
        team_code=team_code,
        team_name=team_name,
        drivers_detected=len(drivers),
        warnings=warnings,
        errors=errors,
        parsed_team=parsed,
    )

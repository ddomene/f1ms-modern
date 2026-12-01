"""Classic fixed-column .txt roster/team exporter and dry-run importer for F1MS Modern."""

from __future__ import annotations

from dataclasses import dataclass, field

from f1ms_engine.models import (
    CarSpec,
    Driver,
    HeadOfAero,
    PitCrew,
    PowerUnitSpec,
    RaceEngineer,
    SportingDirector,
    Team,
    TechnicalChief,
)


@dataclass(slots=True)
class RosterDryRunResult:
    valid: bool
    team_code: str
    team_name: str
    drivers_detected: int
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    parsed_team: Team | None = None


def _clamp_float(val: float, lo: float = 20.0, hi: float = 100.0) -> float:
    return round(max(lo, min(hi, val)), 2)


def _clamp_int(val: int, lo: int = 40, hi: int = 99) -> int:
    return max(lo, min(hi, val))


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
    """Parse a fixed-column F1MS .txt roster file with strict numeric validation and full staff round-trip."""
    errors: list[str] = []
    warnings: list[str] = []
    team_code = "F1T"
    team_name = "Imported F1 Team"
    color = "#e10600"
    budget = 45_000_000
    car = CarSpec()
    pu = PowerUnitSpec()
    technical_chief = TechnicalChief("A. Technical")
    head_of_aero = HeadOfAero("B. Aero")
    sporting_director = SportingDirector("C. Sporting")
    race_engineers: dict[int, RaceEngineer] = {
        1: RaceEngineer("Ing. Carrera #1", assigned_seat=1),
        2: RaceEngineer("Ing. Carrera #2", assigned_seat=2),
    }
    pit_crew = PitCrew()
    drivers: list[Driver] = []

    for lineno, line in enumerate(raw_text.splitlines(), start=1):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith("Seat ") or s == "STAFF":
            continue
        if s.startswith("TEAM "):
            parts = [p.strip() for p in s[5:].split("|")]
            if len(parts) >= 2:
                team_code = "".join(ch for ch in parts[0].upper() if ch.isalnum())[:4] or "F1T"
                team_name = parts[1][:120]
            for p in parts[2:]:
                if p.startswith("COLOR "):
                    cand_color = p[6:].strip()
                    if cand_color.startswith("#") and len(cand_color) in (4, 7):
                        color = cand_color
                elif p.startswith("BUDGET "):
                    try:
                        parsed_budget = int(p[7:].strip())
                        budget = max(0, min(500_000_000, parsed_budget))
                    except ValueError:
                        errors.append(f"Línea {lineno}: valor numérico de BUDGET inválido ('{p[7:].strip()}').")
        elif s.startswith("PU "):
            parts = [p.strip() for p in s[3:].split("|")]
            if parts:
                pu.supplier_name = parts[0][:64]
            for p in parts[1:]:
                if p.startswith("WORKS "):
                    pu.is_works_manufacturer = p[6:].strip().upper() in ("YES", "TRUE", "1")
                else:
                    toks = p.split()
                    kv = dict(zip(toks[0::2], toks[1::2], strict=False))
                    for key, attr in (
                        ("ICE", "ice"),
                        ("TURBO", "turbo"),
                        ("ERS", "ers"),
                        ("GBX", "gearbox"),
                        ("REL", "reliability"),
                    ):
                        if key in kv:
                            try:
                                setattr(pu, attr, _clamp_float(float(kv[key])))
                            except ValueError:
                                errors.append(f"Línea {lineno}: valor de PU '{key}={kv[key]}' inválido.")
        elif s.startswith("CAR "):
            toks = s[4:].split()
            kv = dict(zip(toks[0::2], toks[1::2], strict=False))
            for key, attr in (
                ("FW", "front_wing"),
                ("RW", "rear_wing"),
                ("FLR", "floor"),
                ("SPD", "sidepods"),
                ("CHS", "chassis"),
                ("SUS", "suspension"),
            ):
                if key in kv:
                    try:
                        setattr(car, attr, _clamp_float(float(kv[key])))
                    except ValueError:
                        errors.append(f"Línea {lineno}: valor de CAR '{key}={kv[key]}' inválido.")
        elif s.startswith(("TECHNICAL_CHIEF", "HEAD_OF_AERO", "SPORTING_DIRECTOR", "RACE_ENGINEER_1", "RACE_ENGINEER_2")):
            parts = [p.strip() for p in s.split("|")]
            role_key = parts[0]
            staff_name = parts[1] if len(parts) >= 2 and parts[1] else role_key
            ovr_val = 78
            aff_val = 65.0
            for extra in parts[2:]:
                if extra.startswith("OVR "):
                    try:
                        ovr_val = _clamp_int(int(round(float(extra[4:].strip()))))
                    except ValueError:
                        warnings.append(f"Línea {lineno}: OVR de staff no numérico ignorado.")
                elif extra.startswith("AFF "):
                    try:
                        aff_val = _clamp_float(float(extra[4:].strip()), 0.0, 100.0)
                    except ValueError:
                        warnings.append(f"Línea {lineno}: AFF de ingeniero no numérico ignorado.")
            if role_key == "TECHNICAL_CHIEF":
                technical_chief = TechnicalChief(
                    name=staff_name,
                    chassis_skill=ovr_val,
                    suspension_skill=ovr_val,
                    integration_skill=ovr_val,
                    reliability_skill=ovr_val,
                    leadership=ovr_val,
                )
            elif role_key == "HEAD_OF_AERO":
                head_of_aero = HeadOfAero(
                    name=staff_name,
                    high_speed_aero=ovr_val,
                    low_speed_aero=ovr_val,
                    drs_efficiency=ovr_val,
                    dirty_air_control=ovr_val,
                    quality_control=ovr_val,
                )
            elif role_key == "SPORTING_DIRECTOR":
                sporting_director = SportingDirector(
                    name=staff_name,
                    pit_ops=ovr_val,
                    strategy_rules=ovr_val,
                    training_skill=ovr_val,
                    fatigue_management=ovr_val,
                )
            elif role_key in ("RACE_ENGINEER_1", "RACE_ENGINEER_2"):
                eng_seat = 1 if role_key.endswith("_1") else 2
                race_engineers[eng_seat] = RaceEngineer(
                    name=staff_name,
                    assigned_seat=eng_seat,
                    setup_feedback=ovr_val,
                    communication=ovr_val,
                    race_management=ovr_val,
                    driver_affinity=aff_val,
                )
        elif s.startswith("PIT_CREW"):
            parts = [p.strip() for p in s.split("|")]
            for extra in parts[1:]:
                try:
                    if extra.startswith("Base "):
                        pit_crew.base_stop_time_s = _clamp_float(float(extra[5:].rstrip("s").strip()), 1.9, 4.5)
                    elif extra.startswith("Err "):
                        pit_crew.error_rate = round(
                            max(0.005, min(0.25, float(extra[4:].rstrip("%").strip()) / 100.0)), 4
                        )
                    elif extra.startswith("Fat "):
                        pit_crew.fatigue = _clamp_float(float(extra[4:].rstrip("%").strip()), 0.0, 100.0)
                except ValueError:
                    warnings.append(f"Línea {lineno}: parámetro de PIT_CREW inválido ignorado.")
        elif s.startswith(("C1 ", "C2 ", "RES ")):
            toks = s.split()
            if len(toks) < 15:
                warnings.append(f"Línea de piloto incompleta ignorada: {s}")
                continue
            seat = 1 if toks[0] == "C1" else (2 if toks[0] == "C2" else 0)
            code = "".join(ch for ch in toks[1].upper() if ch.isalnum())[:3] or "DRV"
            # Tail has 12 numeric/short columns: Num Nat Age Qua Pac Ovt Def Tyr Wet Str Con Fbk
            tail = toks[-12:]
            name = " ".join(toks[2:-12]) or code
            try:
                drivers.append(
                    Driver(
                        id=f"{team_code.lower()}-{code.lower()}",
                        code=code,
                        name=name,
                        number=max(1, min(99, int(tail[0]))),
                        nationality=tail[1][:3].upper(),
                        age=max(16, min(55, int(tail[2]))),
                        seat=seat,
                        qua=_clamp_int(int(tail[3])),
                        pac=_clamp_int(int(tail[4])),
                        ovt=_clamp_int(int(tail[5])),
                        def_rating=_clamp_int(int(tail[6])),
                        tyr=_clamp_int(int(tail[7])),
                        wet=_clamp_int(int(tail[8])),
                        str_start=_clamp_int(int(tail[9])),
                        con=_clamp_int(int(tail[10])),
                        fbk=_clamp_int(int(tail[11])),
                    )
                )
            except ValueError as exc:
                errors.append(f"Error numérico en piloto '{s}': {exc}")

    c1_count = sum(1 for d in drivers if d.seat == 1)
    c2_count = sum(1 for d in drivers if d.seat == 2)
    if c1_count != 1 or c2_count != 1:
        errors.append(
            f"Se requiere exactamente 1 piloto titular C1 y 1 piloto titular C2 (detectados: C1={c1_count}, C2={c2_count})."
        )
    race_codes = [d.code for d in drivers if d.seat in (1, 2)]
    if len(set(race_codes)) != len(race_codes):
        errors.append("Los códigos de los dos pilotos titulares no pueden estar duplicados.")

    parsed = (
        Team(
            id=f"team-{team_code.lower()}",
            code=team_code,
            name=team_name,
            primary_color=color,
            budget_usd=budget,
            drivers=drivers,
            technical_chief=technical_chief,
            head_of_aero=head_of_aero,
            sporting_director=sporting_director,
            race_engineers=[race_engineers[1], race_engineers[2]],
            pit_crew=pit_crew,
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

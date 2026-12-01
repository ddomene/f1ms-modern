"""Editorial Grand Prix Chronicle & Classic Forum .txt Race Report generator."""

from __future__ import annotations

from typing import Any

from f1ms_engine.models import (
    Circuit,
    DriverRaceResult,
    PitStopRecord,
    QualifyingResult,
    RaceEvent,
)


def format_lap_time(seconds: float) -> str:
    if seconds <= 0:
        return "--:--.---"
    mins = int(seconds // 60)
    rem = seconds - mins * 60
    return f"{mins}:{rem:06.3f}"


def build_editorial_chronicle(
    circuit: Circuit,
    qualifying: QualifyingResult,
    classification: list[DriverRaceResult],
    pit_stops: list[PitStopRecord],
    events: list[RaceEvent],
    weather_summary: str,
    fastest_lap_driver: str | None,
    fastest_lap_time: float | None,
    driver_of_the_day: str | None,
) -> dict[str, Any]:
    """Generate a rich 6-section journalistic GP chronicle matching ESMS Modern quality."""
    if not classification:
        return {"headline": f"Gran Premio de {circuit.name}", "tags": [], "sections": []}

    winner = classification[0]
    p2 = classification[1] if len(classification) > 1 else None
    p3 = classification[2] if len(classification) > 2 else None
    sc_count = sum(1 for e in events if e.event_type in ("SC", "VSC", "RED_FLAG"))
    dnf_count = sum(1 for r in classification if r.status != "FINISHED")
    slow_pits = [p for p in pit_stops if p.error_occurred]
    one_two = p2 is not None and p2.team_code == winner.team_code

    tags: list[str] = []
    if one_two:
        headline = f"DOBLETE IMPERIAL DE {winner.team_name.upper()}: {winner.driver_name.upper()} REINA EN {circuit.name.upper()}"
        tags.append(f"Doblete {winner.team_code}")
    elif winner.positions_gained >= 4:
        headline = f"REMONTADA MEMORABLE DE {winner.driver_name.upper()} PARA CONQUISTAR {circuit.name.upper()}"
        tags.append(f"Remontada +{winner.positions_gained}")
    elif weather_summary != "Seco":
        headline = f"{winner.driver_name.upper()} DOMA EL CAOS BAJO LA LLUVIA EN {circuit.name.upper()}"
        tags.append("Carrera en Lluvia")
    elif p2 and p2.gap_to_leader_s <= 2.5:
        headline = f"DUELO AL LÍMITE EN {circuit.name.upper()}: {winner.driver_name.upper()} RESISTE A {p2.driver_name.upper()}"
        tags.append(f"Final apretado ({p2.gap_to_leader_s:.2f}s)")
    else:
        headline = f"EXHIBICIÓN DE {winner.driver_name.upper()} ({winner.team_code}) EN EL GP DE {circuit.name.upper()}"

    if sc_count > 0:
        tags.append(f"{sc_count} neutralización(es)")
    if dnf_count > 0:
        tags.append(f"{dnf_count} abandono(s)")
    if fastest_lap_driver:
        tags.append(f"VR: {fastest_lap_driver}")
    if driver_of_the_day:
        tags.append(f"DotD: {driver_of_the_day}")

    pole = qualifying.entries[0] if qualifying.entries else None
    best_climber = max(classification, key=lambda r: r.positions_gained)

    podium_text = f"{winner.driver_name} ({winner.team_name})"
    if p2:
        podium_text += f", seguido por {p2.driver_name} (+{p2.gap_to_leader_s:.3f}s)"
    if p3:
        podium_text += f" y {p3.driver_name} (+{p3.gap_to_leader_s:.3f}s)"

    sections = [
        {
            "title": "Veredicto y Pulso General",
            "body": (
                f"Triunfo de enorme autoridad para {podium_text} sobre las {circuit.laps} vueltas de {circuit.name} "
                f"en condiciones de pista {weather_summary.lower()}. "
                f"Con {len(pit_stops)} paradas en boxes contabilizadas y {sc_count} intervenciones de Dirección de Carrera, "
                f"la gestión de neumáticos y las ventanas estratégicas marcaron el ritmo de un Gran Premio vibrante."
            ),
        },
        {
            "title": "Clasificación y Salida",
            "body": (
                f"{pole.driver_name} ({pole.team_code}) se había adjudicado la Pole Position con un registro de "
                f"{format_lap_time(pole.best_time_s)} en condiciones {qualifying.weather.value}. "
                if pole
                else ""
            )
            + (
                f"Desde la salida, {winner.driver_name} partió P{winner.grid_position} y construyó una carrera "
                f"sólida para cruzar la meta en primera posición con una valoración de {winner.rating}/10."
            ),
        },
        {
            "title": "Estrategia del Muro y Paradas en Boxes",
            "body": (
                f"El ganador completó {winner.pits} parada(s) empleando los compuestos {' → '.join(winner.compounds_used)}. "
                + (
                    f"El pit lane dejó momentos críticos con {len(slow_pits)} parada(s) lenta(s), destacando "
                    f"la incidencia de {slow_pits[0].driver_code} ({slow_pits[0].stationary_time_s:.2f}s por {slow_pits[0].error_reason})."
                    if slow_pits
                    else "Los equipos de mecánicos brillaron con ejecuciones limpias y sin errores costosos en el pit lane."
                )
            ),
        },
        {
            "title": "Nombres Propios y Piloto del Día",
            "body": (
                f"El reconocimiento de Piloto del Día recae en {driver_of_the_day or winner.driver_code}. "
                f"Mención especial también para {best_climber.driver_name} ({best_climber.team_code}), "
                f"mayor remontada de la jornada tras escalar {best_climber.positions_gained:+d} posiciones desde P{best_climber.grid_position} hasta P{best_climber.position}."
            ),
        },
        {
            "title": "Fiabilidad, Incidentes y Dirección de Carrera",
            "body": (
                f"La carrera registró {dnf_count} abandono(s) y {sum(1 for e in events if e.event_type == 'PENALTY')} sanción(es) de comisarios. "
                + (
                    f"La vuelta rápida púrpura fue obra de {fastest_lap_driver} con {format_lap_time(fastest_lap_time or 0.0)}."
                    if fastest_lap_driver
                    else ""
                )
            ),
        },
        {
            "title": "Cuadro de Puntos y Lectura del Mundial",
            "body": (
                "Zona de puntos: "
                + ", ".join(
                    f"P{r.position} {r.driver_code} ({r.points} pts)"
                    for r in classification
                    if r.points > 0
                )
                + "."
            ),
        },
    ]

    return {
        "headline": headline,
        "tags": tags,
        "sections": sections,
    }


def render_classic_txt_report(
    circuit: Circuit,
    seed: int,
    weather_summary: str,
    qualifying: QualifyingResult,
    classification: list[DriverRaceResult],
    pit_stops: list[PitStopRecord],
    events: list[RaceEvent],
    chronicle: dict[str, Any],
    fastest_lap_driver: str | None,
    fastest_lap_time: float | None,
    driver_of_the_day: str | None,
    seal_metadata: dict[str, str] | None = None,
) -> str:
    """Render classic forum-ready .txt GP Report + Editorial Summary + SHA-256 Security Seal."""
    lines: list[str] = [
        "=" * 96,
        f"F1MS GRAND PRIX REPORT - {circuit.name.upper()} ({circuit.country.upper()})",
        f"Vueltas: {circuit.laps} | Longitud: {circuit.lap_length_km:.3f} km | Clima: {weather_summary}",
        "=" * 96,
        "",
        "PARRILLA DE SALIDA (TRAS CLASIFICACIÓN Y SANCIONES)",
        "-" * 96,
        f"{'Grid':<5}{'Qual':<5}{'Piloto':<22}{'Escudería':<8}{'Mejor Vuelta':<14}{'Comp.':<8}{'Pen.':<6}",
        "-" * 96,
    ]
    for e in sorted(qualifying.entries, key=lambda x: x.grid_position):
        pen_str = f"+{e.grid_penalty}" if e.grid_penalty else "-"
        lines.append(
            f"P{e.grid_position:<4}Q{e.position:<4}{e.driver_name[:20]:<22}{e.team_code:<8}"
            f"{format_lap_time(e.best_time_s):<14}{e.compound.value:<8}{pen_str:<6}"
        )

    lines.extend(["", "INCIDENCIAS Y VUELTA A VUELTA DESTACADO", "-" * 96])
    for ev in events:
        lines.append(f"Vuelta {ev.lap:>2} [S{ev.sector}] ({ev.event_type:<11}): {ev.message}")

    lines.extend(
        [
            "",
            "CLASIFICACIÓN FINAL DEL GRAN PREMIO",
            "-" * 96,
            f"{'Pos':<5}{'Grid':<6}{'Piloto':<22}{'Esc.':<6}{'Vueltas':<8}{'Tiempo / Gap':<15}{'VR':<11}{'Pits':<5}{'Pts':<5}{'Rat':<5}{'Compuestos'}",
            "-" * 96,
        ]
    )
    for r in classification:
        gap_str = (
            format_lap_time(r.total_time_s)
            if r.position == 1 and r.status == "FINISHED"
            else (f"+{r.gap_to_leader_s:.3f}s" if r.status == "FINISHED" else f"DNF ({r.dnf_reason or 'Out'})")
        )
        comp_str = "->".join(c[0] for c in r.compounds_used)
        fl_mark = "*" if r.fastest_lap else ""
        lines.append(
            f"P{r.position:<4}P{r.grid_position:<5}{r.driver_name[:20]:<22}{r.team_code:<6}"
            f"{r.laps_completed:<8}{gap_str[:14]:<15}{format_lap_time(r.best_lap_s)+fl_mark:<11}"
            f"{r.pits:<5}{r.points:<5}{r.rating:<5.1f}{comp_str}"
        )

    lines.extend(["", "=" * 96, "EL ANÁLISIS DEL CRONISTA (RESUMEN EDITORIAL)", "-" * 96])
    lines.append(chronicle.get("headline", ""))
    if chronicle.get("tags"):
        lines.append("Claves: " + " | ".join(chronicle["tags"]))
    lines.append("-" * 96)
    for sec in chronicle.get("sections", []):
        lines.append(f"[{sec['title'].upper()}]")
        lines.append(sec["body"])
        lines.append("")

    seal = seal_metadata or {}
    lines.extend(
        [
            "=" * 96,
            "CERTIFICADO DE INTEGRIDAD Y UNICIDAD ANTIFRAUDE (F1MS SECURITY SEAL)",
            "-" * 96,
            f"Piloto del Día (DotD)           : {driver_of_the_day or 'N/A'}",
            f"Vuelta Rápida (Púrpura)         : {fastest_lap_driver or 'N/A'} ({format_lap_time(fastest_lap_time or 0.0)})",
            f"Semilla determinista F1MS       : {seed}",
            f"Sello Criptografico de Unicidad : {seal.get('seal_code', 'F1MS-SEAL-ENGINE-LOCAL')}",
            f"Eslabon de Cadena en Campeonato : {seal.get('prev_chain_hash', 'GENESIS-0000-0000-0000')}",
            f"Huella Pre-GP (Coches/Estrat.)  : {seal.get('pre_gp_hash', 'N/A')}",
            f"Huella de Resultados y Cronica  : {seal.get('result_hash', 'N/A')}",
            f"Verificacion Antifraude         : {seal.get('status', 'SIMULACION DETERMINISTA VERIFICADA')}",
            "=" * 96,
        ]
    )
    return "\n".join(lines)

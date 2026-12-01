"""Editorial Grand Prix Chronicle & Classic Forum .txt Race Report generator."""

from __future__ import annotations

import random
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
    if seconds < 60.0:
        return f"{seconds:.3f}s"
    mins = int(seconds // 60)
    rem = seconds - mins * 60
    return f"{mins}:{rem:06.3f}"


def _format_finish_gap(r: DriverRaceResult) -> str:
    if r.status != "FINISHED":
        return f"DNF ({r.dnf_reason or 'Out'})"
    if r.position == 1:
        return format_lap_time(r.total_time_s)
    if r.laps_down == 1:
        return "+1 Vuelta"
    if r.laps_down > 1:
        return f"+{r.laps_down} Vueltas"
    return f"+{r.gap_to_leader_s:.3f}s"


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
    seed: int = 42,
) -> dict[str, Any]:
    """Generate a rich, deterministically varied 6-section journalistic GP chronicle."""
    if not classification:
        return {"headline": f"Gran Premio de {circuit.name}", "tags": [], "sections": []}

    # Dedicated RNG isolated from physics simulation RNG
    rng = random.Random(seed ^ 0xED17_021A ^ len(classification))

    winner = classification[0]
    p2 = classification[1] if len(classification) > 1 else None
    p3 = classification[2] if len(classification) > 2 else None
    sc_count = sum(1 for e in events if e.event_type in ("SC", "VSC", "RED_FLAG"))
    dnf_count = sum(1 for r in classification if r.status != "FINISHED")
    overtake_count = sum(1 for e in events if e.event_type == "OVERTAKE")
    defense_count = sum(1 for e in events if e.event_type == "DEFENSE")
    penalty_count = sum(1 for e in events if e.event_type == "PENALTY")
    lapped_count = sum(1 for r in classification if r.status == "FINISHED" and r.laps_down > 0)
    slow_pits = [p for p in pit_stops if p.error_occurred]
    one_two = p2 is not None and p2.team_code == winner.team_code
    s1_lm, s2_lm, s3_lm = circuit.sector_landmarks

    tags: list[str] = []
    if one_two:
        headline = rng.choice(
            [
                f"DOBLETE IMPERIAL DE {winner.team_name.upper()}: {winner.driver_name.upper()} REINA EN {circuit.name.upper()}",
                f"GOLPE DE AUTORIDAD DE {winner.team_name.upper()} CON DOBLETE EN {circuit.name.upper()} LIDERADO POR {winner.driver_name.upper()}",
                f"{winner.driver_name.upper()} Y {p2.driver_name.upper()} FIRMAN UN 1-2 INCONTESTABLE PARA {winner.team_name.upper()} EN {circuit.name.upper()}",
            ]
        )
        tags.append(f"Doblete {winner.team_code}")
    elif winner.positions_gained >= 4:
        headline = rng.choice(
            [
                f"REMONTADA MEMORABLE DE {winner.driver_name.upper()} PARA CONQUISTAR {circuit.name.upper()}",
                f"CABALGADA HISTÓRICA: {winner.driver_name.upper()} ESCALA {winner.positions_gained} PLAZAS Y TRIUNFA EN {circuit.name.upper()}",
            ]
        )
        tags.append(f"Remontada +{winner.positions_gained}")
    elif weather_summary != "Seco":
        headline = rng.choice(
            [
                f"{winner.driver_name.upper()} DOMA EL CAOS BAJO LA LLUVIA EN {circuit.name.upper()}",
                f"MAESTRÍA SOBRE MOJADO: {winner.driver_name.upper()} SOBREVIVE AL DILUVIO EN {circuit.name.upper()}",
            ]
        )
        tags.append("Carrera en Lluvia")
    elif p2 and p2.gap_to_leader_s <= 2.5:
        headline = rng.choice(
            [
                f"DUELO AL LÍMITE EN {circuit.name.upper()}: {winner.driver_name.upper()} RESISTE A {p2.driver_name.upper()}",
                f"FINAL DE INFARTO EN {circuit.name.upper()}: {winner.driver_name.upper()} BATE A {p2.driver_name.upper()} POR {p2.gap_to_leader_s:.2f}S",
            ]
        )
        tags.append(f"Final apretado ({p2.gap_to_leader_s:.2f}s)")
    else:
        headline = rng.choice(
            [
                f"EXHIBICIÓN DE {winner.driver_name.upper()} ({winner.team_code}) EN EL GP DE {circuit.name.upper()}",
                f"VICTORIA DE PUÑO DE HIERRO DE {winner.driver_name.upper()} EN {circuit.name.upper()}",
                f"{winner.driver_name.upper()} IMPONE SU LEY EN {circuit.name.upper()} PARA {winner.team_name.upper()}",
            ]
        )

    if sc_count > 0:
        tags.append(f"{sc_count} neutralización(es)")
    if dnf_count > 0:
        tags.append(f"{dnf_count} abandono(s)")
    if overtake_count > 0:
        tags.append(f"{overtake_count} adelantamientos")
    if lapped_count > 0:
        tags.append(f"{lapped_count} doblado(s)")
    if fastest_lap_driver:
        tags.append(f"VR: {fastest_lap_driver}")
    if driver_of_the_day:
        tags.append(f"DotD: {driver_of_the_day}")

    pole = qualifying.entries[0] if qualifying.entries else None
    best_climber = max(classification, key=lambda r: r.positions_gained)
    purple_notes = [line for line in (qualifying.commentary or []) if "PÚRPURA" in line]

    podium_text = f"{winner.driver_name} ({winner.team_name})"
    if p2:
        podium_text += f", seguido por {p2.driver_name} ({_format_finish_gap(p2)})"
    if p3:
        podium_text += f" y {p3.driver_name} ({_format_finish_gap(p3)})"

    verdict_body = rng.choice(
        [
            (
                f"Triunfo de enorme autoridad para {podium_text} sobre las {circuit.laps} vueltas de {circuit.name} "
                f"en condiciones de pista {weather_summary.lower()}. "
                f"Con {len(pit_stops)} paradas en boxes, {overtake_count} adelantamientos registrados en zona clave como {s1_lm} y {s2_lm}, "
                f"y {sc_count} intervenciones de Dirección de Carrera, la gestión del ritmo y las gomas dictó sentencia."
            ),
            (
                f"Jornada de alto voltaje en {circuit.name} ({circuit.country}) resuelta a favor de {podium_text}. "
                f"A lo largo de {circuit.laps} giros bajo clima {weather_summary.lower()}, los adelantamientos en {s2_lm} "
                f"({overtake_count} maniobras limpias y {defense_count} defensas al límite) junto a {len(pit_stops)} pasos por boxes "
                f"mantuvieron la tensión hasta la bandera a cuadros en {s3_lm}."
            ),
            (
                f"Bandera a cuadros en {circuit.name} con {podium_text} ocupando el cajón del podio. "
                f"El desenlace en pista {weather_summary.lower()} combinó {len(pit_stops)} paradas estratégicas, "
                f"{sc_count} neutralización(es) y duelos rueda a rueda desde {s1_lm} hasta la frenada final de {s3_lm}."
            ),
        ]
    )

    qualy_lead = ""
    if pole:
        qualy_lead = rng.choice(
            [
                (
                    f"{pole.driver_name} ({pole.team_code}) se había adjudicado la Pole Position con un registro de "
                    f"{format_lap_time(pole.best_time_s)} en condiciones {qualifying.weather.value}. "
                ),
                (
                    f"La sesión clasificatoria dejó a {pole.driver_name} ({pole.team_code}) al frente de la parrilla "
                    f"tras clavar un {format_lap_time(pole.best_time_s)} sobre asfalto {qualifying.weather.value}. "
                ),
            ]
        )
        if purple_notes:
            qualy_lead += f"En telemetría de sábado brilló el registro púrpura: {purple_notes[0]} "

    qualy_body = qualy_lead + rng.choice(
        [
            (
                f"Desde el apagado de semáforos hacia {s1_lm}, {winner.driver_name} partió P{winner.grid_position} "
                f"y ejecutó una carrera sobresaliente para vencer con una nota editorial de {winner.rating}/10."
            ),
            (
                f"Arrancando desde P{winner.grid_position}, {winner.driver_name} gestionó con templanza la primera curva en {s1_lm} "
                f"y cimentó su victoria paso a paso hasta firmar un {winner.rating}/10 de valoración."
            ),
        ]
    )

    clean_pit_note = rng.choice(
        [
            "Los equipos de mecánicos brillaron con ejecuciones milimétricas y cero errores costosos en el pit lane.",
            "Excelente disciplina en la calle de boxes: todas las detenciones se completaron sin fallos mecánicos ni tuercas rebeldes.",
        ]
    )
    pit_body = (
        f"El vencedor ejecutó {winner.pits} parada(s) enlazando los compuestos {' → '.join(winner.compounds_used)}. "
        + (
            f"El pit lane dejó sobresaltos con {len(slow_pits)} detención(es) problemática(s), destacando "
            f"el contratiempo de {slow_pits[0].driver_code} ({slow_pits[0].stationary_time_s:.2f}s por {slow_pits[0].error_reason})."
            if slow_pits
            else clean_pit_note
        )
    )

    dotd_body = rng.choice(
        [
            (
                f"El trofeo de Piloto del Día recae en {driver_of_the_day or winner.driver_code}. "
                f"Mención destacada para {best_climber.driver_name} ({best_climber.team_code}), "
                f"protagonista de la gran escalada tras progresar {best_climber.positions_gained:+d} posiciones "
                f"(de P{best_climber.grid_position} a P{best_climber.position}) con {best_climber.overtakes_made} adelantamiento(s) en pista."
            ),
            (
                f"La afición y la telemetría coronan a {driver_of_the_day or winner.driver_code} como Piloto del Día. "
                f"También dejó huella {best_climber.driver_name} ({best_climber.team_code}), capaz de remontar "
                f"{best_climber.positions_gained:+d} puestos desde P{best_climber.grid_position} hasta P{best_climber.position} atacando en {s2_lm}."
            ),
        ]
    )

    lapped_clause = (
        f" El ritmo demencial en cabeza dejó a {lapped_count} piloto(s) doblado(s) a una o más vueltas."
        if lapped_count > 0
        else " Todos los monoplazas que vieron la meta terminaron en la misma vuelta del vencedor."
    )
    fl_clause = (
        f" La vuelta rápida púrpura perteneció a {fastest_lap_driver} con un crono de {format_lap_time(fastest_lap_time or 0.0)}."
        if fastest_lap_driver
        else ""
    )
    reliability_body = (
        f"El parte mecánico y disciplinario se saldó con {dnf_count} abandono(s) y {penalty_count} sanción(es) de comisarios."
        + lapped_clause
        + fl_clause
    )

    points_body = (
        "Reparto oficial de puntos: "
        + ", ".join(
            f"P{r.position} {r.driver_code} ({r.points} pts)"
            for r in classification
            if r.points > 0
        )
        + "."
    )

    sections = [
        {"title": "Veredicto y Pulso General", "body": verdict_body},
        {"title": "Clasificación y Salida", "body": qualy_body},
        {"title": "Estrategia del Muro y Paradas en Boxes", "body": pit_body},
        {"title": "Nombres Propios y Piloto del Día", "body": dotd_body},
        {"title": "Fiabilidad, Incidentes y Dirección de Carrera", "body": reliability_body},
        {"title": "Cuadro de Puntos y Lectura del Mundial", "body": points_body},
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
    commentary_density: str = "BALANCED",
) -> str:
    """Render classic forum-ready .txt GP Report + Live Broadcast Commentary + Editorial + SHA-256 Seal."""
    density_label = "EXHAUSTIVA" if str(commentary_density).upper() == "EXHAUSTIVE" else "EQUILIBRADA"
    lines: list[str] = [
        "=" * 96,
        f"F1MS GRAND PRIX REPORT - {circuit.name.upper()} ({circuit.country.upper()})",
        f"Vueltas: {circuit.laps} | Longitud: {circuit.lap_length_km:.3f} km | Clima: {weather_summary} | Crónica: {density_label}",
        "=" * 96,
        "",
        "PARRILLA DE SALIDA (TRAS CLASIFICACIÓN Y SANCIONES)",
        "-" * 96,
        f"{'Grid':<5}{'Qual':<5}{'Piloto':<22}{'Esc.':<7}{'Mejor Vuelta':<14}{'Comp.':<8}{'Pen.':<6}",
        "-" * 96,
    ]
    for e in sorted(qualifying.entries, key=lambda x: x.grid_position):
        pen_str = f"+{e.grid_penalty}" if e.grid_penalty else "-"
        lines.append(
            f"P{e.grid_position:<4}Q{e.position:<4}{e.driver_name[:20]:<22}{e.team_code:<7}"
            f"{format_lap_time(e.best_time_s):<14}{e.compound.value:<8}{pen_str:<6}"
        )

    if qualifying.commentary:
        lines.extend(["", "CRÓNICA Y TELEMETRÍA DE CLASIFICACIÓN (Q1 / Q2 / Q3)", "-" * 96])
        for q_note in qualifying.commentary:
            lines.append(f"  * {q_note}")

    lap_pad = max(2, len(str(circuit.laps)))
    lines.extend(["", f"DIRECTO VUELTA A VUELTA — NARRACIÓN EN VIVO ({density_label})", "-" * 96])
    for ev in events:
        lines.append(f"V{ev.lap:0{lap_pad}d} · S{ev.sector} | {ev.message}")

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
        gap_str = _format_finish_gap(r)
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

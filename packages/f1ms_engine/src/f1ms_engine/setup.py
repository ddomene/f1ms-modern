"""Free Practice (FP1/FP2/FP3) setup feedback engine driven by Drivers + Race Engineers."""

from __future__ import annotations

import random
import zlib

from f1ms_engine.models import (
    CarSetup,
    Circuit,
    Driver,
    ParameterFeedback,
    PracticeDriverReport,
    RaceEngineer,
    Team,
)

_PARAM_LABELS: list[tuple[str, str]] = [
    ("front_wing_angle", "Carga Alerón Delantero"),
    ("rear_wing_angle", "Carga Alerón Trasero"),
    ("camber_stability", "Camber y Estabilidad"),
    ("suspension_height", "Suspensión y Altura"),
    ("differential_brakes", "Diferencial y Frenos"),
]


def driver_target_setup(circuit: Circuit, driver: Driver) -> CarSetup:
    """Subtle deterministic shift of ideal circuit setup according to driver traits."""
    ideal = circuit.ideal_setup
    # Aggressive / overtaking drivers prefer slightly sharper front end
    front_shift = int(round((driver.ovt - 78) * 0.14))
    rear_shift = int(round((driver.def_rating - 78) * 0.12))
    camber_shift = int(round((driver.qua - 78) * 0.10))
    susp_shift = int(round((driver.tyr - 78) * 0.12))
    diff_shift = int(round((driver.con - 78) * 0.10))
    return CarSetup(
        front_wing_angle=ideal.front_wing_angle + front_shift,
        rear_wing_angle=ideal.rear_wing_angle + rear_shift,
        camber_stability=ideal.camber_stability + camber_shift,
        suspension_height=ideal.suspension_height + susp_shift,
        differential_brakes=ideal.differential_brakes + diff_shift,
    ).clamped()


def evaluate_practice_setup(
    team: Team,
    driver: Driver,
    engineer: RaceEngineer,
    circuit: Circuit,
    submitted_setup: CarSetup,
    seed: int,
) -> PracticeDriverReport:
    """Run FP1-FP3 simulation for one car and return Race Engineer setup feedback."""
    driver_hash = zlib.crc32(driver.code.encode("utf-8")) & 0xFFFF_FFFF
    rng = random.Random(seed ^ driver_hash)
    setup = submitted_setup.clamped()
    target = driver_target_setup(circuit, driver)

    # Better engineer feedback + driver feedback + affinity narrows the suggested window
    accuracy_score = (
        0.45 * engineer.setup_feedback
        + 0.25 * engineer.communication
        + 0.15 * engineer.driver_affinity
        + 0.15 * driver.fbk
    )
    window_half_width = max(3, int(round(16 - (accuracy_score / 100.0) * 12)))

    param_reports: list[ParameterFeedback] = []
    total_closeness = 0.0
    optimal_count = 0

    for attr, label in _PARAM_LABELS:
        cur = int(getattr(setup, attr))
        tgt = int(getattr(target, attr))
        diff = abs(cur - tgt)

        if diff <= 4:
            status = "OPTIMAL"
            optimal_count += 1
            note = f"{label}: ventana óptima encontrada ({cur}). El coche responde perfecto."
        elif diff <= 11:
            status = "CLOSE"
            direction = "subir" if cur < tgt else "bajar"
            note = f"{label}: muy cerca del punto ideal; prueba a {direction} ligeramente."
        elif diff <= 22:
            status = "ADJUSTABLE"
            direction = "aumentar" if cur < tgt else "reducir"
            note = f"{label}: el piloto reporta desequilibrio; conviene {direction} este ajuste."
        else:
            status = "OFF"
            direction = "subir bastante" if cur < tgt else "bajar bastante"
            note = f"{label}: muy lejos de la ventana del circuito; hay que {direction}."

        noise = rng.randint(-2, 2)
        sug_min = max(0, tgt - window_half_width + noise)
        sug_max = min(100, tgt + window_half_width + noise)
        if sug_min > sug_max:
            sug_min, sug_max = sug_max, sug_min

        closeness = max(0.0, 1.0 - (diff / 42.0))
        total_closeness += closeness
        param_reports.append(
            ParameterFeedback(
                parameter=attr,
                current_value=cur,
                status=status,
                suggested_min=sug_min,
                suggested_max=sug_max,
                engineer_note=note,
            )
        )

    base_confidence = (total_closeness / len(_PARAM_LABELS)) * 100.0
    affinity_bonus = (engineer.driver_affinity - 50.0) * 0.10
    confidence = round(max(15.0, min(100.0, base_confidence + affinity_bonus)), 1)

    car_factor = (85.0 - team.car.overall) * 0.055 + (85.0 - team.power_unit.effective_power) * 0.035
    driver_factor = (85.0 - driver.qua) * 0.035
    setup_penalty = (100.0 - confidence) * 0.014
    best_lap = round(
        circuit.base_lap_time_s + 0.8 + car_factor + driver_factor + setup_penalty + rng.uniform(-0.18, 0.18),
        3,
    )
    laps_completed = rng.randint(44, 62)

    if confidence >= 90.0:
        radio = (
            f"{engineer.name} a {driver.code}: «¡Clavado! {optimal_count}/5 parámetros en verde, "
            f"confianza del {confidence:.0f}% lista para clasificación.»"
        )
    elif confidence >= 72.0:
        radio = (
            f"{engineer.name} a {driver.code}: «Buena base ({confidence:.0f}%). Con un par de retoques "
            f"antes de Qualy ganamos dos décimas limpias.»"
        )
    else:
        radio = (
            f"{engineer.name} a {driver.code}: «Aún peleamos con el balance ({confidence:.0f}%). "
            f"Revisa los rangos sugeridos en telemetría antes de parque cerrado.»"
        )

    return PracticeDriverReport(
        driver_code=driver.code,
        driver_name=driver.name,
        team_code=team.code,
        seat=driver.seat,
        engineer_name=engineer.name,
        affinity=round(engineer.driver_affinity, 1),
        setup_confidence=confidence,
        best_lap_s=best_lap,
        laps_completed=laps_completed,
        parameters=param_reports,
        radio_summary=radio,
    )

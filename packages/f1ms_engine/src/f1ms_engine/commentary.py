"""Deterministic live-broadcast commentary engine (hybrid journalistic + technical telemetry)."""

from __future__ import annotations

import random

from f1ms_engine.models import (
    Circuit,
    CommentaryDensity,
    Compound,
    Driver,
    ErsMode,
    PaceMode,
    PitStopRecord,
    QualifyingEntry,
    Team,
    Weather,
)

COMPOUND_PLURAL_ES: dict[str, str] = {
    "Soft": "Blandos",
    "Medium": "Medios",
    "Hard": "Duros",
    "Inter": "Intermedios",
    "Wet": "Lluvia Extrema",
}

COMPOUND_SINGULAR_ES: dict[str, str] = {
    "Soft": "compuesto Blando",
    "Medium": "compuesto Medio",
    "Hard": "compuesto Duro",
    "Inter": "compuesto Intermedio",
    "Wet": "neumático de Lluvia Extrema",
}

WEATHER_LABEL_ES: dict[Weather, str] = {
    Weather.DRY: "pista seca",
    Weather.DAMP: "asfalto húmedo",
    Weather.WET: "lluvia moderada",
    Weather.MONSOON: "diluvio intenso",
}


def format_clock_time(seconds: float) -> str:
    """Format a lap time cleanly: 1:30.227 for >=60s or 40.215s for short ovals."""
    if seconds <= 0:
        return "--:--.---"
    if seconds < 60.0:
        return f"{seconds:.3f}s"
    mins = int(seconds // 60)
    rem = seconds - mins * 60
    return f"{mins}:{rem:06.3f}"


def landmark_for(circuit: Circuit, sector: int) -> str:
    """Return the iconic Spanish corner/zone phrase for a given circuit sector (1..3)."""
    idx = max(0, min(2, sector - 1))
    if circuit.sector_landmarks and len(circuit.sector_landmarks) == 3:
        return circuit.sector_landmarks[idx]
    defaults = ("el primer sector", "el segundo sector", "el último sector del trazado")
    return defaults[idx]


def compound_es(comp: Compound | str) -> str:
    key = comp.value if isinstance(comp, Compound) else str(comp)
    return COMPOUND_PLURAL_ES.get(key, key)


def short_name(driver: Driver) -> str:
    """Return journalistic surname or full name cleanly (e.g., 'Hamilton', 'Verstappen')."""
    parts = driver.name.strip().split()
    return parts[-1] if len(parts) >= 2 else driver.name


def build_qualifying_commentary(
    circuit: Circuit,
    entries: list[QualifyingEntry],
    weather: Weather,
    seed: int,
) -> list[str]:
    """Generate vivid hybrid journalistic + technical telemetry commentary for Qualifying (Q1/Q2/Q3)."""
    if not entries:
        return []
    rng = random.Random(seed ^ 0x90A1_C033)
    notes: list[str] = []
    cond_txt = WEATHER_LABEL_ES.get(weather, "pista seca")
    comp_txt = compound_es(entries[0].compound)

    openers = [
        f"[AMBIENTE] Arranca la clasificación en {circuit.name} con {cond_txt}; la parrilla sale a buscar vuelta lanzada con {comp_txt}.",
        f"[AMBIENTE] Semáforo verde para la lucha contra el crono en {circuit.name} ({cond_txt}). Neumáticos {comp_txt} montados desde el primer intento.",
    ]
    notes.append(rng.choice(openers))

    # Q1 summary & eliminated drivers
    q1_elims = [e for e in entries if e.eliminated_in == "Q1"]
    q1_best = min((e for e in entries if e.q1_time_s is not None), key=lambda e: e.q1_time_s or 9999.0, default=None)
    if q1_best and q1_best.q1_time_s:
        if q1_elims:
            elim_names = ", ".join(f"{e.driver_name} ({e.team_code})" for e in q1_elims[:5])
            notes.append(
                f"[Q1] {q1_best.driver_name} ({q1_best.team_code}) marca la referencia inicial con "
                f"{format_clock_time(q1_best.q1_time_s)}. Caen en el primer corte: {elim_names}."
            )
        else:
            notes.append(
                f"[Q1] {q1_best.driver_name} ({q1_best.team_code}) domina la apertura con {format_clock_time(q1_best.q1_time_s)}."
            )

    # Q2 cut
    q2_elims = [e for e in entries if e.eliminated_in == "Q2"]
    q2_best = min((e for e in entries if e.q2_time_s is not None), key=lambda e: e.q2_time_s or 9999.0, default=None)
    if q2_best and q2_best.q2_time_s and q2_elims:
        elim_q2 = ", ".join(f"{e.driver_name} ({e.team_code})" for e in q2_elims[:5])
        notes.append(
            f"[Q2] Evolución notable de la pista: {q2_best.driver_name} ({q2_best.team_code}) lidera la Q2 "
            f"en {format_clock_time(q2_best.q2_time_s)}. Se quedan a las puertas de la Q3: {elim_q2}."
        )

    # Technical Purple Sectors (S1, S2, S3) referencing real circuit corners!
    best_s1 = min(entries, key=lambda e: e.sector1_s)
    best_s2 = min(entries, key=lambda e: e.sector2_s)
    best_s3 = min(entries, key=lambda e: e.sector3_s)
    if best_s1.driver_code == best_s2.driver_code == best_s3.driver_code:
        notes.append(
            f"[TELEMETRÍA · 3 SECTORES PÚRPURA] ¡Vuelta de manual de {best_s1.driver_name} ({best_s1.team_code})! "
            f"Pinta de púrpura S1 ({best_s1.sector1_s:.3f}s en {landmark_for(circuit, 1)}), "
            f"S2 ({best_s2.sector2_s:.3f}s en {landmark_for(circuit, 2)}) y "
            f"S3 ({best_s3.sector3_s:.3f}s en {landmark_for(circuit, 3)})."
        )
    else:
        notes.append(
            f"[TELEMETRÍA · S1 PÚRPURA] {best_s1.driver_name} ({best_s1.team_code}) clava el mejor primer sector "
            f"en {landmark_for(circuit, 1)} deteniendo el parcial en {best_s1.sector1_s:.3f}s."
        )
        notes.append(
            f"[TELEMETRÍA · S2 PÚRPURA] {best_s2.driver_name} ({best_s2.team_code}) vuela en {landmark_for(circuit, 2)} "
            f"y se lleva el récord del segundo sector ({best_s2.sector2_s:.3f}s)."
        )
        notes.append(
            f"[TELEMETRÍA · S3 PÚRPURA] {best_s3.driver_name} ({best_s3.team_code}) marca el mejor tercer parcial "
            f"en {landmark_for(circuit, 3)} con {best_s3.sector3_s:.3f}s."
        )

    # Pole position showdown
    pole = entries[0]
    if len(entries) >= 2:
        p2 = entries[1]
        gap = max(0.0, p2.best_time_s - pole.best_time_s)
        if gap <= 0.08:
            notes.append(
                f"[POLE POSITION] ¡Definición de milésimas en {circuit.name}! {pole.driver_name} ({pole.team_code}) "
                f"asegura la Pole con {format_clock_time(pole.best_time_s)}, apenas +{gap:.3f}s por delante de {p2.driver_name} ({p2.team_code})."
            )
        elif gap >= 0.35:
            notes.append(
                f"[POLE POSITION] ¡Autoridad absoluta de {pole.driver_name} ({pole.team_code})! "
                f"Bate el crono en {format_clock_time(pole.best_time_s)} y mete +{gap:.3f}s a {p2.driver_name} ({p2.team_code})."
            )
        else:
            notes.append(
                f"[POLE POSITION] {pole.driver_name} ({pole.team_code}) conquista la Pole Position en {circuit.name} "
                f"con {format_clock_time(pole.best_time_s)}; {p2.driver_name} ({p2.team_code}) completará la primera fila a +{gap:.3f}s."
            )

    # Grid penalties
    penalized = [e for e in entries if e.grid_penalty > 0]
    if penalized:
        pen_parts = [
            f"{e.driver_name} ({e.team_code}, +{e.grid_penalty} plazas → sale P{e.grid_position})"
            for e in penalized
        ]
        notes.append(
            f"[SANCIONES DE PARRILLA] Aplicadas penalizaciones reglamentarias de Unidad de Potencia: {'; '.join(pen_parts)}."
        )

    return notes


class RaceCommentator:
    """Stateful, deterministic live race narrator with anti-repetition and telemetry awareness."""

    def __init__(
        self,
        circuit: Circuit,
        total_laps: int,
        seed: int,
        density: CommentaryDensity = CommentaryDensity.BALANCED,
    ) -> None:
        self.circuit = circuit
        self.total_laps = total_laps
        self.density = density
        self.rng = random.Random(seed ^ 0xC033_E470)
        self._recent: dict[str, list[int]] = {}
        self.last_pass_between: dict[frozenset[str], tuple[int, str]] = {}
        self.first_wet_switch_done: bool = False
        self.first_dry_switch_done: bool = False
        self.best_lap_so_far: float = 9999.0
        self.best_lap_holder: str | None = None
        self.last_live_fl_lap: int = 0
        self.last_defense_lap: int = -10
        self.midrace_done: bool = False
        self.closing_tension_done: bool = False
        self.final_lap_done: bool = False

    def _pick(self, key: str, options: list[str]) -> str:
        if len(options) <= 1:
            return options[0]
        recent = self._recent.setdefault(key, [])
        candidates = [i for i in range(len(options)) if i not in recent]
        if not candidates:
            candidates = list(range(len(options)))
        chosen = self.rng.choice(candidates)
        recent.append(chosen)
        max_hist = min(2, len(options) - 1)
        if len(recent) > max_hist:
            del recent[:-max_hist]
        return options[chosen]

    def _lm(self, sector: int) -> str:
        return landmark_for(self.circuit, sector)

    # --- Filtering rules by CommentaryDensity ---

    def should_emit_overtake(
        self,
        lap: int,
        position: int,
        teammates: bool,
        is_revenge: bool,
    ) -> bool:
        if self.density == CommentaryDensity.EXHAUSTIVE:
            return True
        laps_left = self.total_laps - lap
        if position <= 5 or (position <= 10 and (teammates or is_revenge or laps_left <= 5)):
            return True
        if position <= 10:
            return self.rng.random() < 0.50
        return self.rng.random() < 0.08

    def should_emit_pit(
        self,
        position: int,
        rec: PitStopRecord,
        flag: str,
        weather_transition: bool,
    ) -> bool:
        if self.density == CommentaryDensity.EXHAUSTIVE:
            return True
        if rec.error_occurred or weather_transition or flag in ("SC", "VSC") or position <= 10:
            return True
        return rec.stationary_time_s <= 2.28

    def should_emit_defense(self, lap: int, position: int) -> bool:
        if self.density == CommentaryDensity.EXHAUSTIVE:
            if position <= 12 and (lap - self.last_defense_lap) >= 2:
                self.last_defense_lap = lap
                return True
            return False
        if position <= 5 and (lap - self.last_defense_lap) >= 5:
            self.last_defense_lap = lap
            return True
        return False

    def check_live_fastest_lap(
        self,
        lap: int,
        driver: Driver,
        team: Team,
        lap_time_s: float,
        sectors: tuple[float, float, float],
        compound: Compound,
        tyre_age: int,
    ) -> str | None:
        """Return a technical live fastest-lap callout when the benchmark drops meaningfully."""
        min_lap = 3 if self.density == CommentaryDensity.EXHAUSTIVE else 5
        min_gain = 0.06 if self.density == CommentaryDensity.EXHAUSTIVE else 0.18
        cooldown = 2 if self.density == CommentaryDensity.EXHAUSTIVE else 5

        if lap >= self.total_laps:
            # Final lap fastest lap is already covered at the finish
            if lap_time_s < self.best_lap_so_far:
                self.best_lap_so_far = lap_time_s
                self.best_lap_holder = driver.code
            return None

        if lap < min_lap:
            if lap_time_s < self.best_lap_so_far:
                self.best_lap_so_far = lap_time_s
                self.best_lap_holder = driver.code
            return None

        if lap_time_s < self.best_lap_so_far - min_gain:
            prev_holder = self.best_lap_holder
            self.best_lap_so_far = lap_time_s
            self.best_lap_holder = driver.code
            if (lap - self.last_live_fl_lap) < cooldown:
                return None
            self.last_live_fl_lap = lap
            s1, s2, s3 = sectors
            t_str = format_clock_time(lap_time_s)
            c_txt = compound_es(compound)
            if prev_holder and prev_holder != driver.code:
                return self._pick(
                    "live_fl_steal",
                    [
                        f"¡Vuelta rápida en pista! {driver.name} ({team.code}) arrebata el mejor giro a {prev_holder} con {t_str} calzando {c_txt} de {tyre_age} vueltas (S1 {s1:.2f} · S2 {s2:.2f} · S3 {s3:.2f}).",
                        f"Telemetría en púrpura: {driver.name} ({team.code}) baja la referencia del GP a {t_str} con neumáticos {c_txt} ({tyre_age}v) y desbanca el tiempo de {prev_holder}.",
                    ],
                )
            return self._pick(
                "live_fl_new",
                [
                    f"¡Ritmo demoledor! {driver.name} ({team.code}) establece la nueva vuelta rápida de carrera en {t_str} sobre {c_txt} ({tyre_age}v · parciales {s1:.2f}/{s2:.2f}/{s3:.2f}).",
                    f"Crono púrpura en el monitor: {driver.name} ({team.code}) marca {t_str} con {c_txt} de {tyre_age} vueltas, mejor registro del Gran Premio hasta el momento.",
                ],
            )
        return None

    # --- Event narrators ---

    def narrate_start(
        self,
        leader: Driver,
        leader_team: Team,
        pole_driver: Driver | None,
        p2_driver: Driver | None,
        best_launcher: tuple[Driver, Team, int] | None,
        weather: Weather,
    ) -> str:
        lm1 = self._lm(1)
        cond = WEATHER_LABEL_ES.get(weather, "pista seca")
        if pole_driver and pole_driver.code != leader.code:
            base = self._pick(
                "start_stolen",
                [
                    f"¡Se apagan los cinco semáforos en {self.circuit.name} ({cond})! Salida fulgurante de {leader.name} ({leader_team.code}), que sorprende al poleman {short_name(pole_driver)} y le arrebata el liderato en {lm1}.",
                    f"¡Arranca el Gran Premio en {self.circuit.name}! {leader.name} ({leader_team.code}) clava el embrague, desborda a {short_name(pole_driver)} en los primeros metros y toma el mando en {lm1}.",
                ],
            )
        else:
            chase = f" con {short_name(p2_driver)} pegado a su alerón trasero" if p2_driver else ""
            base = self._pick(
                "start_held",
                [
                    f"¡Se apagan los semáforos en {self.circuit.name} ({cond})! {leader.name} ({leader_team.code}) defiende la pole con firmeza al paso por {lm1}{chase}.",
                    f"¡En marcha la carrera en {self.circuit.name}! Excelente tracción inicial de {leader.name} ({leader_team.code}), que conserva la primera plaza en {lm1}{chase}.",
                ],
            )
        if best_launcher and best_launcher[2] >= 2 and best_launcher[0].code != leader.code:
            b_drv, b_team, gain = best_launcher
            base += f" Gran arrancada también de {b_drv.name} ({b_team.code}), que escala +{gain} posiciones en la salida."
        return base

    def narrate_weather(self, old_weather: Weather, new_weather: Weather, wetness: float) -> str:
        pct = int(wetness * 100)
        if old_weather == Weather.DRY and new_weather in (Weather.DAMP, Weather.WET):
            return self._pick(
                "weather_rain_start",
                [
                    f"¡Empieza a llover sobre {self.circuit.name}! Las primeras gotas humedecen {self._lm(1)} (humedad en pista {pct}%) y los muros miran el radar.",
                    f"Cambio meteorológico en directo: aparece la lluvia en {self.circuit.name} ({pct}% de humedad en asfalto). Atención a la ventana de Intermedios.",
                ],
            )
        if new_weather == Weather.MONSOON:
            return self._pick(
                "weather_monsoon",
                [
                    f"¡Diluvio sobre {self.circuit.name}! La intensidad del agua dispara la humedad al {pct}% y obliga a extremar precauciones por aquaplaning.",
                    f"Tormenta en pista ({pct}% de humedad): visibilidad muy reducida en {self._lm(2)}; los neumáticos de Lluvia Extrema cobran protagonismo.",
                ],
            )
        if new_weather == Weather.WET:
            return f"La lluvia arrecia en {self.circuit.name}: el asfalto alcanza el {pct}% de humedad y los compuestos de seco empiezan a perder temperatura y agarre."
        if new_weather == Weather.DAMP and old_weather in (Weather.WET, Weather.MONSOON):
            return f"Amaina el chaparrón en {self.circuit.name} (humedad {pct}%): se empieza a intuir un tímido carril menos mojado en {self._lm(2)}."
        return self._pick(
            "weather_dry",
            [
                f"¡Pista seca de nuevo en {self.circuit.name}! El carril bueno ya está limpio ({pct}% humedad) y se abre la ventana para regresar a los slicks.",
                f"Tregua meteorológica: remite la lluvia en {self.circuit.name} ({pct}% de humedad), condiciones ideales para volver a compuestos de seco.",
            ],
        )

    def narrate_pit_stop(
        self,
        driver: Driver,
        team: Team,
        rec: PitStopRecord,
        flag: str,
        weather: Weather,
        gap_ahead: float,
        is_ast: bool,
    ) -> str:
        from_es = compound_es(rec.from_compound)
        to_es = compound_es(rec.to_compound)
        same_comp = rec.from_compound == rec.to_compound
        swap_phrase = f"monta un juego nuevo de {to_es}" if same_comp else f"cambia de {from_es} a {to_es}"
        t_s = rec.stationary_time_s
        fuel_note = f" y reposta {rec.fuel_added_kg:.0f} kg" if rec.fuel_added_kg > 0 else ""

        dry_set = {Compound.SOFT, Compound.MEDIUM, Compound.HARD}
        wet_set = {Compound.INTER, Compound.WET}
        to_wet = rec.from_compound in dry_set and rec.to_compound in wet_set
        to_dry = rec.from_compound in wet_set and rec.to_compound in dry_set

        if rec.error_occurred:
            return self._pick(
                "pit_error",
                [
                    f"¡DRAMA EN EL PIT LANE! Parada desastrosa para {driver.name} ({team.code}): {t_s:.2f}s detenido por {rec.error_reason} al montar {to_es}{fuel_note}.",
                    f"¡Problemas graves en los boxes de {team.name}! {driver.name} pierde un tiempo precioso ({t_s:.2f}s por {rec.error_reason}) en su cambio a {to_es}.",
                ],
            )

        if to_wet:
            if not self.first_wet_switch_done:
                self.first_wet_switch_done = True
                return (
                    f"¡Primer valiente a por gomas de agua! {driver.name} ({team.code}) entra al pit lane, "
                    f"deja los {from_es} y monta {to_es} en {t_s:.2f}s buscando tracción sobre el asfalto mojado."
                )
            return self._pick(
                "pit_to_wet",
                [
                    f"Transición obligada a lluvia: {driver.name} ({team.code}) cambia de {from_es} a {to_es} en {t_s:.2f}s{fuel_note} ante el empeoramiento de la pista.",
                    f"Reacción desde el muro de {team.name}: {driver.name} abandona los {from_es} y calza {to_es} ({t_s:.2f}s) para domar la lluvia.",
                ],
            )

        if to_dry:
            if not self.first_dry_switch_done:
                self.first_dry_switch_done = True
                return (
                    f"¡Apuesta valiente por slicks! {driver.name} ({team.code}) es el primero en soltar los {from_es} "
                    f"y montar {to_es} ({t_s:.2f}s) sobre una pista que comienza a secarse."
                )
            return self._pick(
                "pit_to_dry",
                [
                    f"Regreso a neumáticos de seco: {driver.name} ({team.code}) pasa de {from_es} a {to_es} en {t_s:.2f}s{fuel_note}.",
                    f"Carril seco confirmado: {driver.name} ({team.code}) deja atrás los {from_es} y estrena {to_es} tras una detención de {t_s:.2f}s.",
                ],
            )

        if flag in ("SC", "VSC"):
            tag = "Safety Car" if flag == "SC" else "Virtual Safety Car"
            return self._pick(
                "pit_sc",
                [
                    f"¡Parada de oportunidad bajo {tag}! {driver.name} ({team.code}) aprovecha la neutralización y {swap_phrase} en {t_s:.2f}s{fuel_note} minimizando la pérdida de tiempo.",
                    f"Reflejos rápidos en el muro de {team.name}: {driver.name} entra gratis bajo {tag} y monta {to_es} en {t_s:.2f}s{fuel_note}.",
                ],
            )

        if t_s <= 2.30:
            return self._pick(
                "pit_fast",
                [
                    f"¡Parada relámpago de los mecánicos de {team.name}! {driver.name} {swap_phrase} en unos espectaculares {t_s:.2f}s{fuel_note}.",
                    f"Ejecución de precisión quirúrgica en boxes ({t_s:.2f}s): {driver.name} ({team.code}) sale disparado con {to_es} nuevos{fuel_note}.",
                ],
            )

        if gap_ahead <= 2.4 and weather == Weather.DRY:
            return self._pick(
                "pit_undercut",
                [
                    f"¡Intento de undercut de {team.name}! {driver.name} entra a boxes desde muy cerca, {swap_phrase} ({t_s:.2f}s){fuel_note} y busca ganar posición con vuelta de salida rápida.",
                    f"Movimiento táctico del muro de {team.name}: {driver.name} se detiene para montar {to_es} ({t_s:.2f}s){fuel_note} y lanzar el undercut.",
                ],
            )

        if is_ast:
            return self._pick(
                "pit_planned",
                [
                    f"Llamada estratégica del muro de {team.name}: {driver.name} pasa por boxes, {swap_phrase} en {t_s:.2f}s{fuel_note} y vuelve a pista.",
                    f"Plan ejecutado al milímetro en {team.name}: {driver.name} detiene el coche para calzar {to_es} ({t_s:.2f}s){fuel_note}.",
                ],
            )
        return self._pick(
            "pit_routine",
            [
                f"Paso por el pit lane de {driver.name} ({team.code}): {swap_phrase} en {t_s:.2f}s{fuel_note}.",
                f"Boxes para {driver.name} ({team.code}), que renueva goma y {swap_phrase} ({t_s:.2f}s){fuel_note}.",
            ],
        )

    def narrate_overtake(
        self,
        lap: int,
        sector: int,
        position: int,
        front: Driver,
        front_team: Team,
        front_comp: Compound,
        front_wear: float,
        back: Driver,
        back_team: Team,
        back_comp: Compound,
        back_wear: float,
        drs_enabled: bool,
        ers_mode: ErsMode,
        pace_mode: PaceMode,
        weather: Weather,
    ) -> tuple[str, bool]:
        """Generate rich contextual overtake prose and return (message, is_revenge)."""
        pair = frozenset({front.code, back.code})
        prev = self.last_pass_between.get(pair)
        is_revenge = prev is not None and prev[1] == back.code and (lap - prev[0]) <= 3
        self.last_pass_between[pair] = (lap, front.code)

        lm = self._lm(sector)
        teammates = front_team.code == back_team.code
        laps_left = self.total_laps - lap
        is_oval = self.circuit.category == "OVAL_NA"

        # Technical context clause (grounded strictly in real race telemetry!)
        tech_bits: list[str] = []
        wear_diff = back_wear - front_wear
        if is_oval:
            tech_bits.append("aprovechando el rebufo del óvalo")
        elif drs_enabled and sector in (1, 3):
            tech_bits.append("con el DRS abierto")
        if wear_diff >= 18.0:
            tech_bits.append(
                f"haciendo valer sus {compound_es(front_comp)} más frescos frente a los {compound_es(back_comp)} al {int(back_wear)}% de desgaste"
            )
        elif ers_mode == ErsMode.OVERTAKE:
            tech_bits.append("descargando toda la potencia del ERS")
        elif weather in (Weather.WET, Weather.MONSOON):
            tech_bits.append("abriéndose paso entre el spray de agua")
        elif pace_mode == PaceMode.ATTACK:
            tech_bits.append("en modo ataque total")

        tech_mid = f", {tech_bits[0]}," if tech_bits else ""
        tech_end = f", {tech_bits[0]}" if tech_bits else ""

        # Priority 1: Final-laps drama for P1 / Podium
        if laps_left <= 3 and position == 1:
            rem_txt = "¡EN LA ÚLTIMA VUELTA!" if laps_left == 0 else f"¡A SOLO {laps_left} VUELTAS DEL FINAL!"
            msg = self._pick(
                "ovt_clutch_p1",
                [
                    f"{rem_txt} {front.name} ({front_team.code}) se lanza con todo sobre {back.name} ({back_team.code}) en {lm}{tech_mid} y asalta el liderato en un desenlace de infarto.",
                    f"{rem_txt} ¡Maniobra para la historia en {lm}! {front.name} ({front_team.code}) supera a {back.name} ({back_team.code}){tech_mid} y toma la cabeza rumbo a la bandera a cuadros.",
                ],
            )
            return msg, is_revenge

        # Priority 2: Immediate counter-attack / duel exchange
        if is_revenge:
            pos_txt = "la cabeza de carrera" if position == 1 else f"la {position}.ª plaza"
            msg = self._pick(
                "ovt_revenge",
                [
                    f"¡Respuesta inmediata de {short_name(front)}! El piloto de {front_team.name} no se resigna, le devuelve la maniobra a {short_name(back)} en {lm}{tech_mid} y recupera {pos_txt}.",
                    f"¡Intercambio de golpes sin cuartel! {front.name} ({front_team.code}) contraataca en {lm}{tech_mid} y vuelve a situarse por delante de {short_name(back)} en {pos_txt}.",
                    f"¡No le da tregua! {short_name(front)} ({front_team.code}) se la devuelve al instante a {short_name(back)} ({back_team.code}) en {lm}{tech_mid} para recuperar {pos_txt}.",
                ],
            )
            return msg, is_revenge

        # Priority 3: Teammate duel ("Fuego amigo")
        if teammates:
            pos_txt = "el liderato" if position == 1 else f"la {position}.ª posición"
            msg = self._pick(
                "ovt_teammates",
                [
                    f"¡Fuego amigo en {front_team.name}! {front.name} le enseña el coche a su compañero {back.name} en {lm}{tech_mid} y le arrebata {pos_txt} sin miramientos.",
                    f"¡Duelo interno en {front_team.name}! Tensión en el muro mientras {short_name(front)} supera a {short_name(back)} en {lm}{tech_mid} para ponerse en {pos_txt}.",
                ],
            )
            return msg, is_revenge

        # Priority 4: Lead change (P1)
        if position == 1:
            msg = self._pick(
                "ovt_p1",
                [
                    f"¡CAMBIO DE LÍDER! {front.name} ({front_team.code}) supera con autoridad a {back.name} ({back_team.code}) en {lm}{tech_mid} y manda en el Gran Premio.",
                    f"¡Nuevo líder en {self.circuit.name}! {front.name} ({front_team.code}) apura la trayectoria en {lm}{tech_mid} y deja atrás a {back.name} ({back_team.code}).",
                    f"¡Al frente de la carrera! {short_name(front)} ({front_team.code}) encuentra el hueco exacto sobre {short_name(back)} ({back_team.code}) en {lm}{tech_mid} y se coloca P1.",
                ],
            )
            return msg, is_revenge

        # Priority 5: Podium battle (P2-P3)
        if position in (2, 3):
            msg = self._pick(
                "ovt_podium",
                [
                    f"¡Batalla de podio! {front.name} ({front_team.code}) le gana la partida a {back.name} ({back_team.code}) en {lm}{tech_mid} y asciende a la P{position}.",
                    f"Maniobra limpia por el podio: {front.name} ({front_team.code}) se coloca P{position} tras superar a {short_name(back)} ({back_team.code}) en {lm}{tech_end}.",
                    f"{short_name(front)} ({front_team.code}) aprieta los dientes en {lm}{tech_mid}, supera a {short_name(back)} ({back_team.code}) y se instala en la P{position}.",
                ],
            )
            return msg, is_revenge

        # Priority 6: Points / midfield battle
        zone_tag = "en plena zona de puntos" if position <= 10 else "en el pelotón"
        msg = self._pick(
            "ovt_pack",
            [
                f"Adelantamiento {zone_tag}: {front.name} ({front_team.code}) rebasa a {back.name} ({back_team.code}) en {lm}{tech_mid} y sube a la P{position}.",
                f"Buen movimiento de {short_name(front)} ({front_team.code}) en {lm}{tech_end}: supera a {short_name(back)} ({back_team.code}) y se adjudica la P{position}.",
                f"{front.name} ({front_team.code}) progresa hasta la P{position} tras dejar atrás a {short_name(back)} ({back_team.code}) en {lm}{tech_end}.",
                f"Empuje decidido de {short_name(front)} ({front_team.code}) sobre {short_name(back)} ({back_team.code}) en {lm}{tech_mid} para escalar hasta la P{position}.",
            ],
        )
        return msg, is_revenge

    def narrate_defense(
        self,
        sector: int,
        position: int,
        defender: Driver,
        defender_team: Team,
        attacker: Driver,
        attacker_team: Team,
    ) -> str:
        lm = self._lm(sector)
        pos_txt = "el liderato" if position == 1 else f"la P{position}"
        return self._pick(
            "defense",
            [
                f"¡Defensa de manual de {defender.name} ({defender_team.code})! Cierra la puerta por el interior en {lm} y contiene el ataque de {short_name(attacker)} ({attacker_team.code}) por {pos_txt}.",
                f"¡Aguanta {short_name(defender)}! {attacker.name} ({attacker_team.code}) enseñó el morro en {lm}, pero el piloto de {defender_team.name} defiende {pos_txt} al milímetro.",
                f"Resistencia férrea de {defender.name} ({defender_team.code}) en {lm}: mantiene a raya a {short_name(attacker)} ({attacker_team.code}) a menos de dos décimas en la lucha por {pos_txt}.",
            ],
        )

    def narrate_team_order_swap(
        self,
        sector: int,
        team: Team,
        yielding: Driver,
        passing: Driver,
        new_pos: int,
    ) -> str:
        lm = self._lm(sector)
        return self._pick(
            "team_swap",
            [
                f"Consigna de equipo en {team.name}: {yielding.name} levanta ligeramente en {lm} y cede la P{new_pos} a {passing.name} para maximizar el ritmo del equipo.",
                f"Radio del muro de {team.name}: intercambio limpio de posiciones en {lm}; {short_name(yielding)} abre paso a {passing.name} (ahora P{new_pos}).",
            ],
        )

    def narrate_dnf_mechanical(self, sector: int, driver: Driver, team: Team, reason: str) -> str:
        lm = self._lm(sector)
        return self._pick(
            "dnf_mech",
            [
                f"¡ABANDONO POR FIABILIDAD! {driver.name} ({team.code}) pierde potencia en {lm} por un {reason} y debe aparcar el monoplaza.",
                f"¡Bandera amarilla en {lm}! Humo y pérdida de empuje para {driver.name} ({team.code}): queda fuera de carrera por {reason}.",
            ],
        )

    def narrate_dnf_crash(self, sector: int, driver: Driver, team: Team) -> str:
        lm = self._lm(sector)
        return self._pick(
            "dnf_crash",
            [
                f"¡FUERTE ACCIDENTE EN {lm.upper()}! {driver.name} ({team.code}) pierde el control del monoplaza, impacta contra las barreras y abandona (piloto ileso).",
                f"¡GOLPE CONTRA EL MURO! {driver.name} ({team.code}) se va largo en {lm} y destroza la suspensión contra las protecciones. Fin de carrera para el piloto de {team.name}.",
            ],
        )

    def narrate_dnf_fuel(self, driver: Driver, team: Team) -> str:
        return (
            f"¡SIN COMBUSTIBLE! El monoplaza de {driver.name} ({team.code}) tose y se detiene "
            f"en {self._lm(3)} con el depósito seco; abandono dramático."
        )

    def narrate_dnf_retire(self, driver: Driver, team: Team) -> str:
        return f"Decisión táctica en {team.name}: {driver.name} ({team.code}) enfila el pit lane y retira el coche en el garaje para preservar componentes."

    def narrate_sc(self, cause_crash: bool = False) -> str:
        if cause_crash:
            return self._pick(
                "sc_crash",
                [
                    "¡SAFETY CAR EN PISTA! Dirección de Carrera neutraliza el Gran Premio para retirar el monoplaza accidentado y limpiar los restos de fibra de carbono.",
                    "¡Sale el Coche de Seguridad! El pelotón se reagrupa a velocidad reducida; atención a los muros que buscan una parada estratégica gratuita.",
                ],
            )
        return "¡SAFETY CAR EN PISTA! El coche detenido en una zona comprometida obliga a neutralizar la carrera y reagrupar toda la parrilla."

    def narrate_vsc(self) -> str:
        return self._pick(
            "vsc",
            [
                "¡VIRTUAL SAFETY CAR (VSC)! Los comisarios retiran el coche averiado mientras los pilotos respetan el tiempo delta mínimo en pantalla.",
                "¡Neutralización VSC! Bandera amarilla doble y control de delta en toda la pista; oportunidad táctica exprés para pasar por boxes.",
            ],
        )

    def narrate_red_flag(self, sector: int) -> str:
        return (
            f"¡BANDERA ROJA! Dirección de Carrera detiene el Gran Premio para reparar las protecciones "
            f"en {self._lm(sector)}. Todos los coches regresan al pit lane con cambio libre de neumáticos."
        )

    def narrate_restart(self, prev_flag: str, leader: Driver, leader_team: Team) -> str:
        if prev_flag == "RED":
            return (
                f"¡RELANZAMIENTO TRAS BANDERA ROJA! Vuelve la acción en {self.circuit.name}: "
                f"{leader.name} ({leader_team.code}) encabeza el pelotón con gomas nuevas hacia {self._lm(1)}."
            )
        if prev_flag == "SC":
            return (
                f"¡Se marcha el Safety Car! {leader.name} ({leader_team.code}) dicta el ritmo en {self._lm(3)} "
                f"y pisa a fondo para relanzar el Gran Premio."
            )
        return f"¡Bandera verde! Termina el Virtual Safety Car y se reanuda la batalla a ritmo real en {self.circuit.name}."

    def narrate_track_limits_penalty(self, sector: int, driver: Driver, team: Team) -> str:
        return (
            f"Sanción de comisarios (+5s) para {driver.name} ({team.code}) tras exceder reiteradamente "
            f"los límites de pista en {self._lm(sector)}."
        )

    def narrate_two_compounds_penalty(self, driver: Driver, team: Team) -> str:
        return (
            f"Penalización reglamentaria de +30s impuesta a {driver.name} ({team.code}) "
            "por completar la carrera seca sin emplear al menos dos compuestos distintos."
        )

    def check_race_milestones(
        self,
        lap: int,
        flag: str,
        leader: Driver,
        leader_team: Team,
        leader_comp: Compound,
        leader_wear: float,
        p2: Driver | None,
        p2_team: Team | None,
        gap_p2: float,
    ) -> str | None:
        if flag != "GREEN" or self.total_laps < 12:
            return None
        laps_left = self.total_laps - lap

        # Mid-race pulse
        if not self.midrace_done and lap == self.total_laps // 2:
            self.midrace_done = True
            if p2 and p2_team:
                return (
                    f"[ECUADOR DEL GP] Llegamos a mitad de carrera en {self.circuit.name}: "
                    f"{leader.name} ({leader_team.code}) lidera con {compound_es(leader_comp)} ({int(leader_wear)}% desgaste) "
                    f"con +{gap_p2:.2f}s sobre {p2.name} ({p2_team.code})."
                )
            return f"[ECUADOR DEL GP] Mitad de distancia cumplida con {leader.name} ({leader_team.code}) al frente."

        # Closing 5 laps tension if tight fight
        if not self.closing_tension_done and laps_left == 5 and p2 and p2_team and gap_p2 <= 2.5:
            self.closing_tension_done = True
            return (
                f"[RECTA FINAL · 5 VUELTAS] ¡Tensión máxima en {self.circuit.name}! "
                f"{p2.name} ({p2_team.code}) acecha a {leader.name} ({leader_team.code}) a tan solo +{gap_p2:.2f}s por la victoria."
            )

        # White flag / Final lap
        if not self.final_lap_done and lap == self.total_laps and p2 and p2_team and gap_p2 <= 1.8:
            self.final_lap_done = True
            return (
                f"[ÚLTIMA VUELTA] ¡Giro definitivo en {self.circuit.name}! "
                f"Solo +{gap_p2:.2f}s separan a {leader.name} ({leader_team.code}) y {p2.name} ({p2_team.code}) rumbo a la bandera a cuadros."
            )
        return None

    def narrate_final_fastest_lap(self, driver: Driver, team: Team, lap_time_s: float) -> str:
        return (
            f"Vuelta rápida púrpura definitiva del GP para {driver.name} ({team.code}), "
            f"que dejó el récord del día en {format_clock_time(lap_time_s)}."
        )

    def narrate_finish(
        self,
        winner: Driver,
        winner_team: Team,
        p2: Driver | None,
        p2_team: Team | None,
        gap_p2: float,
    ) -> str:
        lm3 = self._lm(3)
        if p2 and p2_team and gap_p2 <= 0.6:
            return (
                f"¡BANDERA A CUADROS DE PHOTO FINISH! {winner.name} ({winner_team.name}) cruza la meta tras {lm3} "
                f"y se lleva una victoria agónica en {self.circuit.name} por apenas +{gap_p2:.3f}s sobre {p2.name} ({p2_team.code})."
            )
        if p2 and p2_team and gap_p2 <= 2.5:
            return (
                f"¡BANDERA A CUADROS! {winner.name} ({winner_team.name}) resiste la presión final de {p2.name} ({p2_team.code}) "
                f"y conquista {self.circuit.name} con un margen de +{gap_p2:.3f}s."
            )
        return (
            f"¡BANDERA A CUADROS! Triunfo incontestable de {winner.name} ({winner_team.name}) "
            f"en {self.circuit.name}, cerrando un Gran Premio brillante."
        )

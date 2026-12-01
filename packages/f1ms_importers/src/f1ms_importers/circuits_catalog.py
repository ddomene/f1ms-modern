"""Offline catalog of 26 real Formula 1 circuits with physics profiles and 2D SVG layouts."""

from __future__ import annotations

from f1ms_engine.models import CarSetup, Circuit


def _build_catalog() -> list[Circuit]:
    return [
        Circuit(
            id="bahrain", slug="bahrain", name="Bahrain International Circuit (Sakhir)", country="Bahrain",
            laps=57, lap_length_km=5.412, base_lap_time_s=91.4, pit_lane_loss_s=22.5,
            high_speed_weight=0.22, medium_speed_weight=0.26, low_speed_weight=0.24, power_weight=0.28,
            tyre_abrasion=1.35, overtaking_difficulty=0.42, rain_probability=0.04, sc_probability=0.40, drs_zones=3,
            ideal_setup=CarSetup(58, 60, 52, 58, 62),
            svg_points=[(140, 480), (540, 480), (520, 390), (420, 370), (470, 290), (760, 250), (840, 170), (650, 120), (560, 210), (440, 220), (350, 140), (220, 220), (280, 340), (140, 380)],
        ),
        Circuit(
            id="jeddah", slug="jeddah", name="Jeddah Corniche Circuit", country="Saudi Arabia",
            laps=50, lap_length_km=6.174, base_lap_time_s=89.6, pit_lane_loss_s=20.4,
            high_speed_weight=0.42, medium_speed_weight=0.20, low_speed_weight=0.08, power_weight=0.30,
            tyre_abrasion=0.82, overtaking_difficulty=0.48, rain_probability=0.03, sc_probability=0.78, drs_zones=3,
            ideal_setup=CarSetup(36, 34, 62, 70, 48),
            svg_points=[(100, 450), (260, 430), (350, 370), (480, 340), (620, 290), (790, 240), (900, 160), (850, 120), (690, 210), (540, 260), (410, 290), (290, 360), (160, 400)],
        ),
        Circuit(
            id="melbourne", slug="melbourne", name="Albert Park Circuit (Melbourne)", country="Australia",
            laps=58, lap_length_km=5.278, base_lap_time_s=77.8, pit_lane_loss_s=21.0,
            high_speed_weight=0.32, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.22,
            tyre_abrasion=0.95, overtaking_difficulty=0.55, rain_probability=0.24, sc_probability=0.65, drs_zones=4,
            ideal_setup=CarSetup(62, 64, 58, 56, 52),
            svg_points=[(180, 470), (480, 470), (620, 410), (780, 430), (860, 300), (760, 160), (540, 130), (360, 180), (240, 140), (150, 230), (230, 340)],
        ),
        Circuit(
            id="suzuka", slug="suzuka", name="Suzuka International Racing Course", country="Japan",
            laps=53, lap_length_km=5.807, base_lap_time_s=90.2, pit_lane_loss_s=22.4,
            high_speed_weight=0.44, medium_speed_weight=0.28, low_speed_weight=0.10, power_weight=0.18,
            tyre_abrasion=1.32, overtaking_difficulty=0.68, rain_probability=0.38, sc_probability=0.48, drs_zones=1,
            ideal_setup=CarSetup(76, 78, 66, 68, 46),
            svg_points=[(160, 430), (420, 440), (520, 360), (610, 390), (730, 320), (860, 220), (780, 130), (600, 160), (500, 290), (380, 210), (240, 170), (140, 250), (210, 350)],
        ),
        Circuit(
            id="shanghai", slug="shanghai", name="Shanghai International Circuit", country="China",
            laps=56, lap_length_km=5.451, base_lap_time_s=95.0, pit_lane_loss_s=22.2,
            high_speed_weight=0.25, medium_speed_weight=0.30, low_speed_weight=0.18, power_weight=0.27,
            tyre_abrasion=1.18, overtaking_difficulty=0.45, rain_probability=0.30, sc_probability=0.42, drs_zones=2,
            ideal_setup=CarSetup(64, 62, 56, 58, 54),
            svg_points=[(160, 460), (580, 460), (740, 410), (850, 280), (760, 150), (340, 150), (260, 230), (420, 290), (340, 360), (200, 340)],
        ),
        Circuit(
            id="miami", slug="miami", name="Miami International Autodrome", country="USA",
            laps=57, lap_length_km=5.412, base_lap_time_s=89.1, pit_lane_loss_s=20.8,
            high_speed_weight=0.28, medium_speed_weight=0.22, low_speed_weight=0.22, power_weight=0.28,
            tyre_abrasion=0.92, overtaking_difficulty=0.46, rain_probability=0.22, sc_probability=0.58, drs_zones=3,
            ideal_setup=CarSetup(50, 48, 54, 52, 58),
            svg_points=[(130, 440), (460, 460), (840, 410), (880, 280), (680, 220), (580, 150), (420, 180), (300, 140), (180, 230), (230, 330)],
        ),
        Circuit(
            id="imola", slug="imola", name="Autodromo Enzo e Dino Ferrari (Imola)", country="Italy",
            laps=63, lap_length_km=4.909, base_lap_time_s=76.9, pit_lane_loss_s=24.8,
            high_speed_weight=0.30, medium_speed_weight=0.32, low_speed_weight=0.18, power_weight=0.20,
            tyre_abrasion=0.96, overtaking_difficulty=0.78, rain_probability=0.32, sc_probability=0.56, drs_zones=1,
            ideal_setup=CarSetup(68, 70, 56, 48, 56),
            svg_points=[(150, 420), (390, 460), (640, 440), (840, 360), (880, 240), (740, 160), (540, 190), (380, 150), (210, 230), (140, 330)],
        ),
        Circuit(
            id="monaco", slug="monaco", name="Circuit de Monaco (Monte Carlo)", country="Monaco",
            laps=78, lap_length_km=3.337, base_lap_time_s=72.4, pit_lane_loss_s=19.8,
            high_speed_weight=0.06, medium_speed_weight=0.20, low_speed_weight=0.64, power_weight=0.10,
            tyre_abrasion=0.68, overtaking_difficulty=0.95, rain_probability=0.28, sc_probability=0.80, drs_zones=1,
            ideal_setup=CarSetup(94, 96, 44, 38, 72),
            svg_points=[(180, 470), (340, 440), (520, 380), (760, 320), (860, 200), (780, 140), (680, 210), (720, 250), (560, 260), (420, 220), (280, 270), (220, 370)],
        ),
        Circuit(
            id="montreal", slug="montreal", name="Circuit Gilles-Villeneuve (Montreal)", country="Canada",
            laps=70, lap_length_km=4.361, base_lap_time_s=73.6, pit_lane_loss_s=18.9,
            high_speed_weight=0.18, medium_speed_weight=0.18, low_speed_weight=0.30, power_weight=0.34,
            tyre_abrasion=0.84, overtaking_difficulty=0.40, rain_probability=0.36, sc_probability=0.72, drs_zones=3,
            ideal_setup=CarSetup(44, 42, 48, 44, 70),
            svg_points=[(140, 360), (300, 420), (520, 400), (740, 360), (880, 290), (840, 230), (660, 250), (460, 220), (260, 240), (130, 290)],
        ),
        Circuit(
            id="barcelona", slug="barcelona", name="Circuit de Barcelona-Catalunya", country="Spain",
            laps=66, lap_length_km=4.657, base_lap_time_s=75.8, pit_lane_loss_s=21.6,
            high_speed_weight=0.36, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.18,
            tyre_abrasion=1.34, overtaking_difficulty=0.60, rain_probability=0.16, sc_probability=0.34, drs_zones=2,
            ideal_setup=CarSetup(74, 76, 62, 64, 52),
            svg_points=[(150, 440), (540, 440), (760, 400), (860, 280), (760, 160), (560, 140), (440, 230), (320, 170), (190, 240), (250, 340)],
        ),
        Circuit(
            id="spielberg", slug="spielberg", name="Red Bull Ring (Spielberg)", country="Austria",
            laps=71, lap_length_km=4.318, base_lap_time_s=66.4, pit_lane_loss_s=20.2,
            high_speed_weight=0.28, medium_speed_weight=0.24, low_speed_weight=0.18, power_weight=0.30,
            tyre_abrasion=1.08, overtaking_difficulty=0.38, rain_probability=0.35, sc_probability=0.45, drs_zones=3,
            ideal_setup=CarSetup(54, 56, 58, 56, 60),
            svg_points=[(170, 450), (580, 450), (840, 340), (760, 150), (520, 190), (420, 270), (260, 210), (160, 310)],
        ),
        Circuit(
            id="silverstone", slug="silverstone", name="Silverstone Circuit", country="United Kingdom",
            laps=52, lap_length_km=5.891, base_lap_time_s=87.8, pit_lane_loss_s=20.6,
            high_speed_weight=0.48, medium_speed_weight=0.24, low_speed_weight=0.08, power_weight=0.20,
            tyre_abrasion=1.38, overtaking_difficulty=0.46, rain_probability=0.46, sc_probability=0.55, drs_zones=2,
            ideal_setup=CarSetup(72, 74, 68, 72, 46),
            svg_points=[(170, 420), (380, 460), (620, 440), (820, 360), (870, 220), (730, 130), (540, 160), (460, 260), (310, 160), (160, 250)],
        ),
        Circuit(
            id="hungaroring", slug="hungaroring", name="Hungaroring (Budapest)", country="Hungary",
            laps=70, lap_length_km=4.381, base_lap_time_s=78.4, pit_lane_loss_s=20.8,
            high_speed_weight=0.18, medium_speed_weight=0.36, low_speed_weight=0.34, power_weight=0.12,
            tyre_abrasion=1.12, overtaking_difficulty=0.82, rain_probability=0.26, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(86, 88, 56, 52, 62),
            svg_points=[(180, 460), (560, 460), (720, 380), (640, 290), (800, 210), (700, 130), (480, 150), (380, 250), (260, 200), (160, 320)],
        ),
        Circuit(
            id="spa", slug="spa", name="Circuit de Spa-Francorchamps", country="Belgium",
            laps=44, lap_length_km=7.004, base_lap_time_s=105.4, pit_lane_loss_s=22.8,
            high_speed_weight=0.40, medium_speed_weight=0.22, low_speed_weight=0.08, power_weight=0.30,
            tyre_abrasion=1.22, overtaking_difficulty=0.36, rain_probability=0.58, sc_probability=0.60, drs_zones=2,
            ideal_setup=CarSetup(48, 46, 64, 66, 48),
            svg_points=[(150, 460), (310, 410), (440, 300), (680, 150), (860, 180), (820, 320), (640, 370), (520, 450), (340, 480), (190, 500)],
        ),
        Circuit(
            id="zandvoort", slug="zandvoort", name="Circuit Zandvoort", country="Netherlands",
            laps=72, lap_length_km=4.259, base_lap_time_s=72.2, pit_lane_loss_s=21.2,
            high_speed_weight=0.34, medium_speed_weight=0.36, low_speed_weight=0.18, power_weight=0.12,
            tyre_abrasion=1.26, overtaking_difficulty=0.76, rain_probability=0.42, sc_probability=0.52, drs_zones=2,
            ideal_setup=CarSetup(82, 84, 66, 62, 52),
            svg_points=[(160, 440), (480, 450), (760, 390), (840, 240), (700, 140), (540, 220), (420, 150), (240, 200), (180, 330)],
        ),
        Circuit(
            id="monza", slug="monza", name="Autodromo Nazionale Monza", country="Italy",
            laps=53, lap_length_km=5.793, base_lap_time_s=80.6, pit_lane_loss_s=23.6,
            high_speed_weight=0.22, medium_speed_weight=0.12, low_speed_weight=0.14, power_weight=0.52,
            tyre_abrasion=0.88, overtaking_difficulty=0.34, rain_probability=0.20, sc_probability=0.46, drs_zones=2,
            ideal_setup=CarSetup(18, 16, 56, 62, 64),
            svg_points=[(140, 470), (620, 470), (840, 430), (870, 300), (700, 220), (460, 160), (240, 180), (170, 300)],
        ),
        Circuit(
            id="baku", slug="baku", name="Baku City Circuit", country="Azerbaijan",
            laps=51, lap_length_km=6.003, base_lap_time_s=103.2, pit_lane_loss_s=20.5,
            high_speed_weight=0.14, medium_speed_weight=0.14, low_speed_weight=0.36, power_weight=0.36,
            tyre_abrasion=0.78, overtaking_difficulty=0.42, rain_probability=0.10, sc_probability=0.78, drs_zones=2,
            ideal_setup=CarSetup(34, 32, 46, 48, 72),
            svg_points=[(120, 460), (680, 460), (860, 420), (860, 260), (640, 260), (640, 160), (420, 160), (340, 240), (220, 240), (160, 350)],
        ),
        Circuit(
            id="singapore", slug="singapore", name="Marina Bay Street Circuit", country="Singapore",
            laps=62, lap_length_km=4.940, base_lap_time_s=94.8, pit_lane_loss_s=28.2,
            high_speed_weight=0.10, medium_speed_weight=0.24, low_speed_weight=0.52, power_weight=0.14,
            tyre_abrasion=1.06, overtaking_difficulty=0.84, rain_probability=0.36, sc_probability=0.85, drs_zones=4,
            ideal_setup=CarSetup(88, 90, 48, 42, 68),
            svg_points=[(160, 450), (480, 470), (780, 430), (860, 300), (760, 170), (520, 150), (380, 230), (240, 180), (140, 290)],
        ),
        Circuit(
            id="austin", slug="austin", name="Circuit of the Americas (Austin)", country="USA",
            laps=56, lap_length_km=5.513, base_lap_time_s=96.4, pit_lane_loss_s=20.9,
            high_speed_weight=0.34, medium_speed_weight=0.28, low_speed_weight=0.18, power_weight=0.20,
            tyre_abrasion=1.24, overtaking_difficulty=0.44, rain_probability=0.20, sc_probability=0.48, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 60, 56, 56),
            svg_points=[(150, 440), (420, 470), (680, 390), (880, 220), (800, 140), (540, 240), (440, 160), (260, 210), (190, 330)],
        ),
        Circuit(
            id="mexico", slug="mexico", name="Autódromo Hermanos Rodríguez", country="Mexico",
            laps=71, lap_length_km=4.304, base_lap_time_s=78.6, pit_lane_loss_s=22.4,
            high_speed_weight=0.16, medium_speed_weight=0.24, low_speed_weight=0.30, power_weight=0.30,
            tyre_abrasion=0.86, overtaking_difficulty=0.52, rain_probability=0.18, sc_probability=0.46, drs_zones=3,
            ideal_setup=CarSetup(84, 86, 52, 52, 64),
            svg_points=[(140, 450), (620, 450), (840, 370), (820, 210), (620, 150), (440, 220), (300, 180), (170, 280)],
        ),
        Circuit(
            id="interlagos", slug="interlagos", name="Autódromo José Carlos Pace (Interlagos)", country="Brazil",
            laps=71, lap_length_km=4.309, base_lap_time_s=71.2, pit_lane_loss_s=20.4,
            high_speed_weight=0.28, medium_speed_weight=0.30, low_speed_weight=0.18, power_weight=0.24,
            tyre_abrasion=1.14, overtaking_difficulty=0.38, rain_probability=0.52, sc_probability=0.66, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 58, 56, 54),
            svg_points=[(160, 430), (460, 470), (760, 400), (840, 250), (680, 150), (520, 260), (420, 190), (250, 230), (160, 330)],
        ),
        Circuit(
            id="las-vegas", slug="las-vegas", name="Las Vegas Strip Circuit", country="USA",
            laps=50, lap_length_km=6.201, base_lap_time_s=94.2, pit_lane_loss_s=20.6,
            high_speed_weight=0.20, medium_speed_weight=0.14, low_speed_weight=0.22, power_weight=0.44,
            tyre_abrasion=0.74, overtaking_difficulty=0.35, rain_probability=0.04, sc_probability=0.60, drs_zones=2,
            ideal_setup=CarSetup(26, 24, 54, 58, 66),
            svg_points=[(130, 460), (760, 460), (880, 360), (820, 180), (580, 160), (460, 250), (260, 220), (140, 320)],
        ),
        Circuit(
            id="lusail", slug="lusail", name="Lusail International Circuit (Qatar)", country="Qatar",
            laps=57, lap_length_km=5.419, base_lap_time_s=83.4, pit_lane_loss_s=24.6,
            high_speed_weight=0.46, medium_speed_weight=0.32, low_speed_weight=0.06, power_weight=0.16,
            tyre_abrasion=1.45, overtaking_difficulty=0.58, rain_probability=0.03, sc_probability=0.44, drs_zones=1,
            ideal_setup=CarSetup(76, 78, 68, 70, 48),
            svg_points=[(160, 450), (560, 450), (820, 380), (860, 220), (700, 140), (460, 160), (340, 250), (200, 220), (140, 340)],
        ),
        Circuit(
            id="abu-dhabi", slug="abu-dhabi", name="Yas Marina Circuit (Abu Dhabi)", country="UAE",
            laps=58, lap_length_km=5.281, base_lap_time_s=86.2, pit_lane_loss_s=21.5,
            high_speed_weight=0.24, medium_speed_weight=0.28, low_speed_weight=0.24, power_weight=0.24,
            tyre_abrasion=0.98, overtaking_difficulty=0.48, rain_probability=0.02, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(60, 62, 56, 56, 58),
            svg_points=[(140, 440), (480, 470), (820, 410), (860, 250), (660, 170), (440, 160), (280, 240), (160, 330)],
        ),
        # Historic Bonus Circuits
        Circuit(
            id="sepang", slug="sepang", name="Sepang International Circuit", country="Malaysia",
            laps=56, lap_length_km=5.543, base_lap_time_s=93.8, pit_lane_loss_s=22.0,
            high_speed_weight=0.36, medium_speed_weight=0.26, low_speed_weight=0.14, power_weight=0.24,
            tyre_abrasion=1.32, overtaking_difficulty=0.38, rain_probability=0.64, sc_probability=0.50, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 60, 60, 52),
            svg_points=[(150, 460), (660, 460), (840, 360), (740, 220), (500, 260), (680, 160), (360, 150), (180, 280)],
        ),
        Circuit(
            id="hockenheim", slug="hockenheim", name="Hockenheimring", country="Germany",
            laps=67, lap_length_km=4.574, base_lap_time_s=74.8, pit_lane_loss_s=20.0,
            high_speed_weight=0.26, medium_speed_weight=0.26, low_speed_weight=0.22, power_weight=0.26,
            tyre_abrasion=1.05, overtaking_difficulty=0.40, rain_probability=0.38, sc_probability=0.54, drs_zones=3,
            ideal_setup=CarSetup(56, 58, 56, 54, 58),
            svg_points=[(160, 440), (480, 460), (840, 320), (800, 160), (520, 200), (340, 170), (180, 280)],
        ),
    ]


CIRCUITS_CATALOG: list[Circuit] = _build_catalog()
CIRCUITS_BY_SLUG: dict[str, Circuit] = {c.slug: c for c in CIRCUITS_CATALOG}


def get_circuit(slug: str) -> Circuit | None:
    return CIRCUITS_BY_SLUG.get(slug.lower().strip())


def match_circuit_by_name(name: str, country: str = "") -> Circuit:
    """Fuzzy match an external API circuit name/country onto the real offline catalog."""
    hay = f"{name} {country}".lower()
    keywords: list[tuple[str, str]] = [
        ("bahrain", "bahrain"), ("sakhir", "bahrain"),
        ("jeddah", "jeddah"), ("saudi", "jeddah"),
        ("melbourne", "melbourne"), ("albert park", "melbourne"), ("australia", "melbourne"),
        ("suzuka", "suzuka"), ("japan", "suzuka"),
        ("shanghai", "shanghai"), ("china", "shanghai"),
        ("miami", "miami"),
        ("imola", "imola"), ("emilia", "imola"), ("enzo", "imola"),
        ("monaco", "monaco"), ("monte carlo", "monaco"),
        ("villeneuve", "montreal"), ("canada", "montreal"), ("montreal", "montreal"),
        ("catalunya", "barcelona"), ("barcelona", "barcelona"), ("spain", "barcelona"),
        ("red bull ring", "spielberg"), ("spielberg", "spielberg"), ("austria", "spielberg"),
        ("silverstone", "silverstone"), ("british", "silverstone"), ("uk", "silverstone"),
        ("hungaroring", "hungaroring"), ("hungary", "hungaroring"),
        ("spa", "spa"), ("belgium", "spa"),
        ("zandvoort", "zandvoort"), ("netherlands", "zandvoort"),
        ("monza", "monza"),
        ("baku", "baku"), ("azerbaijan", "baku"),
        ("marina bay", "singapore"), ("singapore", "singapore"),
        ("americas", "austin"), ("austin", "austin"),
        ("rodr", "mexico"), ("mexico", "mexico"),
        ("interlagos", "interlagos"), ("carlos pace", "interlagos"), ("brazil", "interlagos"),
        ("vegas", "las-vegas"),
        ("losail", "lusail"), ("lusail", "lusail"), ("qatar", "lusail"),
        ("yas marina", "abu-dhabi"), ("abu dhabi", "abu-dhabi"), ("uae", "abu-dhabi"),
        ("sepang", "sepang"), ("malaysia", "sepang"),
        ("hockenheim", "hockenheim"), ("germany", "hockenheim"),
    ]
    for kw, slug in keywords:
        if kw in hay:
            return CIRCUITS_BY_SLUG[slug]
    # Fallback deterministically based on name hash
    idx = abs(hash(hay)) % len(CIRCUITS_CATALOG)
    return CIRCUITS_CATALOG[idx]

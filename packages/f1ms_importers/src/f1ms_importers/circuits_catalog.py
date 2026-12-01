"""Offline catalog of 64 real Formula 1 (2000–2026), FIA Grade 1 & North American oval circuits with physics profiles and 2D SVG layouts."""

from __future__ import annotations

import zlib

from f1ms_engine.models import CarSetup, Circuit


def _build_catalog() -> list[Circuit]:
    return [
        # =====================================================================
        # 1. MODERN F1 CALENDAR (2025 24-ROUND BASE AT INDICES 0..23 + MADRING 2026)
        # =====================================================================
        Circuit(
            id="bahrain", slug="bahrain", name="Bahrain International Circuit (Sakhir)", country="Bahrain",
            laps=57, lap_length_km=5.412, base_lap_time_s=91.4, pit_lane_loss_s=22.5,
            high_speed_weight=0.22, medium_speed_weight=0.26, low_speed_weight=0.24, power_weight=0.28,
            tyre_abrasion=1.35, overtaking_difficulty=0.42, rain_probability=0.04, sc_probability=0.40, drs_zones=3,
            ideal_setup=CarSetup(58, 60, 52, 58, 62),
            svg_points=[(140, 480), (540, 480), (520, 390), (420, 370), (470, 290), (760, 250), (840, 170), (650, 120), (560, 210), (440, 220), (350, 140), (220, 220), (280, 340), (140, 380)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2004–2010, 2012–2026",
        ),
        Circuit(
            id="jeddah", slug="jeddah", name="Jeddah Corniche Circuit", country="Saudi Arabia",
            laps=50, lap_length_km=6.174, base_lap_time_s=89.6, pit_lane_loss_s=20.4,
            high_speed_weight=0.42, medium_speed_weight=0.20, low_speed_weight=0.08, power_weight=0.30,
            tyre_abrasion=0.82, overtaking_difficulty=0.48, rain_probability=0.03, sc_probability=0.78, drs_zones=3,
            ideal_setup=CarSetup(36, 34, 62, 70, 48),
            svg_points=[(100, 450), (260, 430), (350, 370), (480, 340), (620, 290), (790, 240), (900, 160), (850, 120), (690, 210), (540, 260), (410, 290), (290, 360), (160, 400)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2021–2026",
        ),
        Circuit(
            id="melbourne", slug="melbourne", name="Albert Park Circuit (Melbourne)", country="Australia",
            laps=58, lap_length_km=5.278, base_lap_time_s=77.8, pit_lane_loss_s=21.0,
            high_speed_weight=0.32, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.22,
            tyre_abrasion=0.95, overtaking_difficulty=0.55, rain_probability=0.24, sc_probability=0.65, drs_zones=4,
            ideal_setup=CarSetup(62, 64, 58, 56, 52),
            svg_points=[(180, 470), (480, 470), (620, 410), (780, 430), (860, 300), (760, 160), (540, 130), (360, 180), (240, 140), (150, 230), (230, 340)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1996–2019, 2022–2026",
        ),
        Circuit(
            id="suzuka", slug="suzuka", name="Suzuka International Racing Course", country="Japan",
            laps=53, lap_length_km=5.807, base_lap_time_s=90.2, pit_lane_loss_s=22.4,
            high_speed_weight=0.44, medium_speed_weight=0.28, low_speed_weight=0.10, power_weight=0.18,
            tyre_abrasion=1.32, overtaking_difficulty=0.68, rain_probability=0.38, sc_probability=0.48, drs_zones=1,
            ideal_setup=CarSetup(76, 78, 66, 68, 46),
            svg_points=[(160, 430), (420, 440), (520, 360), (610, 390), (730, 320), (860, 220), (780, 130), (600, 160), (500, 290), (380, 210), (240, 170), (140, 250), (210, 350)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1987–2006, 2009–2019, 2022–2026",
        ),
        Circuit(
            id="shanghai", slug="shanghai", name="Shanghai International Circuit", country="China",
            laps=56, lap_length_km=5.451, base_lap_time_s=95.0, pit_lane_loss_s=22.2,
            high_speed_weight=0.25, medium_speed_weight=0.30, low_speed_weight=0.18, power_weight=0.27,
            tyre_abrasion=1.18, overtaking_difficulty=0.45, rain_probability=0.30, sc_probability=0.42, drs_zones=2,
            ideal_setup=CarSetup(64, 62, 56, 58, 54),
            svg_points=[(160, 460), (580, 460), (740, 410), (850, 280), (760, 150), (340, 150), (260, 230), (420, 290), (340, 360), (200, 340)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2004–2019, 2024–2026",
        ),
        Circuit(
            id="miami", slug="miami", name="Miami International Autodrome", country="USA",
            laps=57, lap_length_km=5.412, base_lap_time_s=89.1, pit_lane_loss_s=20.8,
            high_speed_weight=0.28, medium_speed_weight=0.22, low_speed_weight=0.22, power_weight=0.28,
            tyre_abrasion=0.92, overtaking_difficulty=0.46, rain_probability=0.22, sc_probability=0.58, drs_zones=3,
            ideal_setup=CarSetup(50, 48, 54, 52, 58),
            svg_points=[(130, 440), (460, 460), (840, 410), (880, 280), (680, 220), (580, 150), (420, 180), (300, 140), (180, 230), (230, 330)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2022–2026",
        ),
        Circuit(
            id="imola", slug="imola", name="Autodromo Enzo e Dino Ferrari (Imola)", country="Italy",
            laps=63, lap_length_km=4.909, base_lap_time_s=76.9, pit_lane_loss_s=24.8,
            high_speed_weight=0.30, medium_speed_weight=0.32, low_speed_weight=0.18, power_weight=0.20,
            tyre_abrasion=0.96, overtaking_difficulty=0.78, rain_probability=0.32, sc_probability=0.56, drs_zones=1,
            ideal_setup=CarSetup(68, 70, 56, 48, 56),
            svg_points=[(150, 420), (390, 460), (640, 440), (840, 360), (880, 240), (740, 160), (540, 190), (380, 150), (210, 230), (140, 330)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1980–2006, 2020–2025",
        ),
        Circuit(
            id="monaco", slug="monaco", name="Circuit de Monaco (Monte Carlo)", country="Monaco",
            laps=78, lap_length_km=3.337, base_lap_time_s=72.4, pit_lane_loss_s=19.8,
            high_speed_weight=0.06, medium_speed_weight=0.20, low_speed_weight=0.64, power_weight=0.10,
            tyre_abrasion=0.68, overtaking_difficulty=0.95, rain_probability=0.28, sc_probability=0.80, drs_zones=1,
            ideal_setup=CarSetup(94, 96, 44, 38, 72),
            svg_points=[(180, 470), (340, 440), (520, 380), (760, 320), (860, 200), (780, 140), (680, 210), (720, 250), (560, 260), (420, 220), (280, 270), (220, 370)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1950, 1955–2019, 2021–2026",
        ),
        Circuit(
            id="montreal", slug="montreal", name="Circuit Gilles-Villeneuve (Montreal)", country="Canada",
            laps=70, lap_length_km=4.361, base_lap_time_s=73.6, pit_lane_loss_s=18.9,
            high_speed_weight=0.18, medium_speed_weight=0.18, low_speed_weight=0.30, power_weight=0.34,
            tyre_abrasion=0.84, overtaking_difficulty=0.40, rain_probability=0.36, sc_probability=0.72, drs_zones=3,
            ideal_setup=CarSetup(44, 42, 48, 44, 70),
            svg_points=[(140, 360), (300, 420), (520, 400), (740, 360), (880, 290), (840, 230), (660, 250), (460, 220), (260, 240), (130, 290)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1978–2008, 2010–2019, 2022–2026",
        ),
        Circuit(
            id="barcelona", slug="barcelona", name="Circuit de Barcelona-Catalunya", country="Spain",
            laps=66, lap_length_km=4.657, base_lap_time_s=75.8, pit_lane_loss_s=21.6,
            high_speed_weight=0.36, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.18,
            tyre_abrasion=1.34, overtaking_difficulty=0.60, rain_probability=0.16, sc_probability=0.34, drs_zones=2,
            ideal_setup=CarSetup(74, 76, 62, 64, 52),
            svg_points=[(150, 440), (540, 440), (760, 400), (860, 280), (760, 160), (560, 140), (440, 230), (320, 170), (190, 240), (250, 340)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1991–2026",
        ),
        Circuit(
            id="spielberg", slug="spielberg", name="Red Bull Ring (Spielberg)", country="Austria",
            laps=71, lap_length_km=4.318, base_lap_time_s=66.4, pit_lane_loss_s=20.2,
            high_speed_weight=0.28, medium_speed_weight=0.24, low_speed_weight=0.18, power_weight=0.30,
            tyre_abrasion=1.08, overtaking_difficulty=0.38, rain_probability=0.35, sc_probability=0.45, drs_zones=3,
            ideal_setup=CarSetup(54, 56, 58, 56, 60),
            svg_points=[(170, 450), (580, 450), (840, 340), (760, 150), (520, 190), (420, 270), (260, 210), (160, 310)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1997–2003, 2014–2026",
        ),
        Circuit(
            id="silverstone", slug="silverstone", name="Silverstone Circuit", country="United Kingdom",
            laps=52, lap_length_km=5.891, base_lap_time_s=87.8, pit_lane_loss_s=20.6,
            high_speed_weight=0.48, medium_speed_weight=0.24, low_speed_weight=0.08, power_weight=0.20,
            tyre_abrasion=1.38, overtaking_difficulty=0.46, rain_probability=0.46, sc_probability=0.55, drs_zones=2,
            ideal_setup=CarSetup(72, 74, 68, 72, 46),
            svg_points=[(170, 420), (380, 460), (620, 440), (820, 360), (870, 220), (730, 130), (540, 160), (460, 260), (310, 160), (160, 250)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1950–2026",
        ),
        Circuit(
            id="hungaroring", slug="hungaroring", name="Hungaroring (Budapest)", country="Hungary",
            laps=70, lap_length_km=4.381, base_lap_time_s=78.4, pit_lane_loss_s=20.8,
            high_speed_weight=0.18, medium_speed_weight=0.36, low_speed_weight=0.34, power_weight=0.12,
            tyre_abrasion=1.12, overtaking_difficulty=0.82, rain_probability=0.26, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(86, 88, 56, 52, 62),
            svg_points=[(180, 460), (560, 460), (720, 380), (640, 290), (800, 210), (700, 130), (480, 150), (380, 250), (260, 200), (160, 320)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1986–2026",
        ),
        Circuit(
            id="spa", slug="spa", name="Circuit de Spa-Francorchamps", country="Belgium",
            laps=44, lap_length_km=7.004, base_lap_time_s=105.4, pit_lane_loss_s=22.8,
            high_speed_weight=0.40, medium_speed_weight=0.22, low_speed_weight=0.08, power_weight=0.30,
            tyre_abrasion=1.22, overtaking_difficulty=0.36, rain_probability=0.58, sc_probability=0.60, drs_zones=2,
            ideal_setup=CarSetup(48, 46, 64, 66, 48),
            svg_points=[(150, 460), (310, 410), (440, 300), (680, 150), (860, 180), (820, 320), (640, 370), (520, 450), (340, 480), (190, 500)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1950–2026",
        ),
        Circuit(
            id="zandvoort", slug="zandvoort", name="Circuit Zandvoort", country="Netherlands",
            laps=72, lap_length_km=4.259, base_lap_time_s=72.2, pit_lane_loss_s=21.2,
            high_speed_weight=0.34, medium_speed_weight=0.36, low_speed_weight=0.18, power_weight=0.12,
            tyre_abrasion=1.26, overtaking_difficulty=0.76, rain_probability=0.42, sc_probability=0.52, drs_zones=2,
            ideal_setup=CarSetup(82, 84, 66, 62, 52),
            svg_points=[(160, 440), (480, 450), (760, 390), (840, 240), (700, 140), (540, 220), (420, 150), (240, 200), (180, 330)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1952–1985, 2021–2026",
        ),
        Circuit(
            id="monza", slug="monza", name="Autodromo Nazionale Monza", country="Italy",
            laps=53, lap_length_km=5.793, base_lap_time_s=80.6, pit_lane_loss_s=23.6,
            high_speed_weight=0.22, medium_speed_weight=0.12, low_speed_weight=0.14, power_weight=0.52,
            tyre_abrasion=0.88, overtaking_difficulty=0.34, rain_probability=0.20, sc_probability=0.46, drs_zones=2,
            ideal_setup=CarSetup(18, 16, 56, 62, 64),
            svg_points=[(140, 470), (620, 470), (840, 430), (870, 300), (700, 220), (460, 160), (240, 180), (170, 300)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1950–2026",
        ),
        Circuit(
            id="baku", slug="baku", name="Baku City Circuit", country="Azerbaijan",
            laps=51, lap_length_km=6.003, base_lap_time_s=103.2, pit_lane_loss_s=20.5,
            high_speed_weight=0.14, medium_speed_weight=0.14, low_speed_weight=0.36, power_weight=0.36,
            tyre_abrasion=0.78, overtaking_difficulty=0.42, rain_probability=0.10, sc_probability=0.78, drs_zones=2,
            ideal_setup=CarSetup(34, 32, 46, 48, 72),
            svg_points=[(120, 460), (680, 460), (860, 420), (860, 260), (640, 260), (640, 160), (420, 160), (340, 240), (220, 240), (160, 350)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2016–2019, 2021–2026",
        ),
        Circuit(
            id="singapore", slug="singapore", name="Marina Bay Street Circuit", country="Singapore",
            laps=62, lap_length_km=4.940, base_lap_time_s=94.8, pit_lane_loss_s=28.2,
            high_speed_weight=0.10, medium_speed_weight=0.24, low_speed_weight=0.52, power_weight=0.14,
            tyre_abrasion=1.06, overtaking_difficulty=0.84, rain_probability=0.36, sc_probability=0.85, drs_zones=4,
            ideal_setup=CarSetup(88, 90, 48, 42, 68),
            svg_points=[(160, 450), (480, 470), (780, 430), (860, 300), (760, 170), (520, 150), (380, 230), (240, 180), (140, 290)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2008–2019, 2022–2026",
        ),
        Circuit(
            id="austin", slug="austin", name="Circuit of the Americas (Austin)", country="USA",
            laps=56, lap_length_km=5.513, base_lap_time_s=96.4, pit_lane_loss_s=20.9,
            high_speed_weight=0.34, medium_speed_weight=0.28, low_speed_weight=0.18, power_weight=0.20,
            tyre_abrasion=1.24, overtaking_difficulty=0.44, rain_probability=0.20, sc_probability=0.48, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 60, 56, 56),
            svg_points=[(150, 440), (420, 470), (680, 390), (880, 220), (800, 140), (540, 240), (440, 160), (260, 210), (190, 330)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2012–2019, 2021–2026",
        ),
        Circuit(
            id="mexico", slug="mexico", name="Autódromo Hermanos Rodríguez", country="Mexico",
            laps=71, lap_length_km=4.304, base_lap_time_s=78.6, pit_lane_loss_s=22.4,
            high_speed_weight=0.16, medium_speed_weight=0.24, low_speed_weight=0.30, power_weight=0.30,
            tyre_abrasion=0.86, overtaking_difficulty=0.52, rain_probability=0.18, sc_probability=0.46, drs_zones=3,
            ideal_setup=CarSetup(84, 86, 52, 52, 64),
            svg_points=[(140, 450), (620, 450), (840, 370), (820, 210), (620, 150), (440, 220), (300, 180), (170, 280)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1963–1992, 2015–2019, 2021–2026",
        ),
        Circuit(
            id="interlagos", slug="interlagos", name="Autódromo José Carlos Pace (Interlagos)", country="Brazil",
            laps=71, lap_length_km=4.309, base_lap_time_s=71.2, pit_lane_loss_s=20.4,
            high_speed_weight=0.28, medium_speed_weight=0.30, low_speed_weight=0.18, power_weight=0.24,
            tyre_abrasion=1.14, overtaking_difficulty=0.38, rain_probability=0.52, sc_probability=0.66, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 58, 56, 54),
            svg_points=[(160, 430), (460, 470), (760, 400), (840, 250), (680, 150), (520, 260), (420, 190), (250, 230), (160, 330)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="1973–2019, 2021–2026",
        ),
        Circuit(
            id="las-vegas", slug="las-vegas", name="Las Vegas Strip Circuit", country="USA",
            laps=50, lap_length_km=6.201, base_lap_time_s=94.2, pit_lane_loss_s=20.6,
            high_speed_weight=0.20, medium_speed_weight=0.14, low_speed_weight=0.22, power_weight=0.44,
            tyre_abrasion=0.74, overtaking_difficulty=0.35, rain_probability=0.04, sc_probability=0.60, drs_zones=2,
            ideal_setup=CarSetup(26, 24, 54, 58, 66),
            svg_points=[(130, 460), (760, 460), (880, 360), (820, 180), (580, 160), (460, 250), (260, 220), (140, 320)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2023–2026",
        ),
        Circuit(
            id="lusail", slug="lusail", name="Lusail International Circuit (Qatar)", country="Qatar",
            laps=57, lap_length_km=5.419, base_lap_time_s=83.4, pit_lane_loss_s=24.6,
            high_speed_weight=0.46, medium_speed_weight=0.32, low_speed_weight=0.06, power_weight=0.16,
            tyre_abrasion=1.45, overtaking_difficulty=0.58, rain_probability=0.03, sc_probability=0.44, drs_zones=1,
            ideal_setup=CarSetup(76, 78, 68, 70, 48),
            svg_points=[(160, 450), (560, 450), (820, 380), (860, 220), (700, 140), (460, 160), (340, 250), (200, 220), (140, 340)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2021, 2023–2026",
        ),
        Circuit(
            id="abu-dhabi", slug="abu-dhabi", name="Yas Marina Circuit (Abu Dhabi)", country="UAE",
            laps=58, lap_length_km=5.281, base_lap_time_s=86.2, pit_lane_loss_s=21.5,
            high_speed_weight=0.24, medium_speed_weight=0.28, low_speed_weight=0.24, power_weight=0.24,
            tyre_abrasion=0.98, overtaking_difficulty=0.48, rain_probability=0.02, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(60, 62, 56, 56, 58),
            svg_points=[(140, 440), (480, 470), (820, 410), (860, 250), (660, 170), (440, 160), (280, 240), (160, 330)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2009–2026",
        ),
        # =====================================================================
        # 2. 2026 NEW ADDITION
        # =====================================================================
        Circuit(
            id="madring", slug="madring", name="Madring (Circuito de Madrid – IFEMA)", country="Spain",
            laps=57, lap_length_km=5.414, base_lap_time_s=87.4, pit_lane_loss_s=21.2,
            high_speed_weight=0.32, medium_speed_weight=0.26, low_speed_weight=0.20, power_weight=0.22,
            tyre_abrasion=1.08, overtaking_difficulty=0.50, rain_probability=0.14, sc_probability=0.62, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 60, 54, 58),
            svg_points=[(150, 450), (480, 460), (740, 420), (870, 320), (860, 180), (700, 130), (540, 190), (420, 150), (240, 190), (160, 320)],
            fia_grade="Grade 1", category="F1_CURRENT", f1_years="2026+",
        ),
        # =====================================================================
        # 3. F1 WORLD CHAMPIONSHIP CIRCUITS RACED BETWEEN 2000 AND 2025
        # =====================================================================
        Circuit(
            id="sepang", slug="sepang", name="Sepang International Circuit", country="Malaysia",
            laps=56, lap_length_km=5.543, base_lap_time_s=93.8, pit_lane_loss_s=22.0,
            high_speed_weight=0.36, medium_speed_weight=0.26, low_speed_weight=0.14, power_weight=0.24,
            tyre_abrasion=1.32, overtaking_difficulty=0.38, rain_probability=0.64, sc_probability=0.50, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 60, 60, 52),
            svg_points=[(150, 460), (660, 460), (840, 360), (740, 220), (500, 260), (680, 160), (360, 150), (180, 280)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1999–2017",
        ),
        Circuit(
            id="hockenheim", slug="hockenheim", name="Hockenheimring", country="Germany",
            laps=67, lap_length_km=4.574, base_lap_time_s=74.8, pit_lane_loss_s=20.0,
            high_speed_weight=0.26, medium_speed_weight=0.26, low_speed_weight=0.22, power_weight=0.26,
            tyre_abrasion=1.05, overtaking_difficulty=0.40, rain_probability=0.38, sc_probability=0.54, drs_zones=3,
            ideal_setup=CarSetup(56, 58, 56, 54, 58),
            svg_points=[(160, 440), (480, 460), (840, 320), (800, 160), (520, 200), (340, 170), (180, 280)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1970–2006, 2008–2019",
        ),
        Circuit(
            id="nurburgring", slug="nurburgring", name="Nürburgring GP-Strecke", country="Germany",
            laps=60, lap_length_km=5.148, base_lap_time_s=87.6, pit_lane_loss_s=21.8,
            high_speed_weight=0.26, medium_speed_weight=0.34, low_speed_weight=0.22, power_weight=0.18,
            tyre_abrasion=1.10, overtaking_difficulty=0.54, rain_probability=0.52, sc_probability=0.48, drs_zones=2,
            ideal_setup=CarSetup(72, 74, 58, 56, 58),
            svg_points=[(160, 440), (520, 460), (760, 410), (850, 270), (720, 150), (540, 220), (420, 140), (230, 180), (140, 310)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1984–2007, 2009, 2011, 2020",
        ),
        Circuit(
            id="magny-cours", slug="magny-cours", name="Circuit de Nevers Magny-Cours", country="France",
            laps=70, lap_length_km=4.411, base_lap_time_s=75.2, pit_lane_loss_s=19.6,
            high_speed_weight=0.34, medium_speed_weight=0.26, low_speed_weight=0.24, power_weight=0.16,
            tyre_abrasion=1.04, overtaking_difficulty=0.66, rain_probability=0.30, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(70, 72, 62, 58, 56),
            svg_points=[(150, 450), (520, 460), (820, 380), (840, 260), (620, 240), (690, 140), (420, 160), (260, 240), (160, 340)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1991–2008",
        ),
        Circuit(
            id="indianapolis", slug="indianapolis", name="Indianapolis Motor Speedway (Road Course)", country="USA",
            laps=73, lap_length_km=4.192, base_lap_time_s=71.8, pit_lane_loss_s=20.8,
            high_speed_weight=0.26, medium_speed_weight=0.20, low_speed_weight=0.20, power_weight=0.34,
            tyre_abrasion=1.18, overtaking_difficulty=0.44, rain_probability=0.24, sc_probability=0.48, drs_zones=2,
            ideal_setup=CarSetup(44, 42, 60, 64, 56),
            svg_points=[(140, 460), (760, 460), (860, 360), (820, 180), (620, 150), (560, 290), (420, 220), (320, 310), (170, 240), (130, 360)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2000–2007",
        ),
        Circuit(
            id="istanbul", slug="istanbul", name="Intercity Istanbul Park", country="Turkey",
            laps=58, lap_length_km=5.338, base_lap_time_s=85.6, pit_lane_loss_s=21.4,
            high_speed_weight=0.42, medium_speed_weight=0.24, low_speed_weight=0.14, power_weight=0.20,
            tyre_abrasion=1.36, overtaking_difficulty=0.40, rain_probability=0.28, sc_probability=0.44, drs_zones=2,
            ideal_setup=CarSetup(70, 72, 66, 66, 52),
            svg_points=[(140, 440), (540, 470), (830, 400), (870, 230), (700, 140), (520, 170), (380, 260), (250, 180), (140, 280)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2005–2011, 2020–2021",
        ),
        Circuit(
            id="fuji", slug="fuji", name="Fuji Speedway", country="Japan",
            laps=67, lap_length_km=4.563, base_lap_time_s=78.4, pit_lane_loss_s=21.0,
            high_speed_weight=0.24, medium_speed_weight=0.24, low_speed_weight=0.20, power_weight=0.32,
            tyre_abrasion=1.06, overtaking_difficulty=0.42, rain_probability=0.46, sc_probability=0.52, drs_zones=1,
            ideal_setup=CarSetup(50, 48, 56, 58, 60),
            svg_points=[(120, 460), (820, 460), (870, 340), (720, 250), (760, 150), (520, 160), (360, 240), (220, 200), (140, 330)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1976–1977, 2007–2008",
        ),
        Circuit(
            id="valencia-street", slug="valencia-street", name="Valencia Street Circuit", country="Spain",
            laps=57, lap_length_km=5.419, base_lap_time_s=98.2, pit_lane_loss_s=22.6,
            high_speed_weight=0.14, medium_speed_weight=0.22, low_speed_weight=0.38, power_weight=0.26,
            tyre_abrasion=0.90, overtaking_difficulty=0.74, rain_probability=0.08, sc_probability=0.64, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 50, 46, 68),
            svg_points=[(130, 450), (440, 460), (780, 430), (870, 310), (740, 210), (560, 240), (420, 150), (220, 180), (150, 310)],
            fia_grade="Grade 1 (Histórico)", category="F1_2000_2025", f1_years="2008–2012",
        ),
        Circuit(
            id="yeongam", slug="yeongam", name="Korea International Circuit (Yeongam)", country="South Korea",
            laps=55, lap_length_km=5.615, base_lap_time_s=98.6, pit_lane_loss_s=22.4,
            high_speed_weight=0.26, medium_speed_weight=0.26, low_speed_weight=0.22, power_weight=0.26,
            tyre_abrasion=1.14, overtaking_difficulty=0.46, rain_probability=0.34, sc_probability=0.58, drs_zones=2,
            ideal_setup=CarSetup(60, 62, 56, 56, 60),
            svg_points=[(140, 470), (620, 470), (860, 390), (820, 220), (620, 150), (480, 250), (340, 160), (190, 240), (160, 360)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2010–2013",
        ),
        Circuit(
            id="buddh", slug="buddh", name="Buddh International Circuit (Greater Noida)", country="India",
            laps=60, lap_length_km=5.125, base_lap_time_s=86.4, pit_lane_loss_s=21.8,
            high_speed_weight=0.36, medium_speed_weight=0.26, low_speed_weight=0.14, power_weight=0.24,
            tyre_abrasion=1.20, overtaking_difficulty=0.44, rain_probability=0.06, sc_probability=0.40, drs_zones=2,
            ideal_setup=CarSetup(62, 64, 62, 60, 56),
            svg_points=[(150, 450), (580, 470), (850, 360), (840, 200), (620, 140), (480, 220), (320, 170), (180, 260), (150, 360)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2011–2013",
        ),
        Circuit(
            id="sochi", slug="sochi", name="Sochi Autodrom", country="Russia",
            laps=53, lap_length_km=5.848, base_lap_time_s=94.8, pit_lane_loss_s=22.8,
            high_speed_weight=0.22, medium_speed_weight=0.24, low_speed_weight=0.28, power_weight=0.26,
            tyre_abrasion=0.76, overtaking_difficulty=0.58, rain_probability=0.22, sc_probability=0.56, drs_zones=2,
            ideal_setup=CarSetup(58, 60, 54, 52, 64),
            svg_points=[(140, 450), (540, 460), (810, 410), (860, 260), (700, 160), (500, 190), (380, 140), (220, 220), (150, 330)],
            fia_grade="Grade 1 (Histórico)", category="F1_2000_2025", f1_years="2014–2021",
        ),
        Circuit(
            id="paul-ricard", slug="paul-ricard", name="Circuit Paul Ricard (Le Castellet)", country="France",
            laps=53, lap_length_km=5.842, base_lap_time_s=92.4, pit_lane_loss_s=22.0,
            high_speed_weight=0.34, medium_speed_weight=0.24, low_speed_weight=0.14, power_weight=0.28,
            tyre_abrasion=1.22, overtaking_difficulty=0.44, rain_probability=0.18, sc_probability=0.34, drs_zones=2,
            ideal_setup=CarSetup(54, 56, 62, 64, 52),
            svg_points=[(130, 440), (480, 460), (850, 430), (870, 260), (620, 180), (460, 240), (280, 170), (150, 290)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="1971–1990, 2018–2022",
        ),
        Circuit(
            id="mugello", slug="mugello", name="Autodromo Internazionale del Mugello", country="Italy",
            laps=59, lap_length_km=5.245, base_lap_time_s=78.8, pit_lane_loss_s=21.6,
            high_speed_weight=0.50, medium_speed_weight=0.26, low_speed_weight=0.06, power_weight=0.18,
            tyre_abrasion=1.42, overtaking_difficulty=0.66, rain_probability=0.20, sc_probability=0.62, drs_zones=1,
            ideal_setup=CarSetup(78, 80, 70, 72, 46),
            svg_points=[(140, 460), (640, 460), (840, 380), (870, 220), (720, 140), (540, 210), (400, 150), (240, 210), (160, 340)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2020",
        ),
        Circuit(
            id="portimao", slug="portimao", name="Autódromo Internacional do Algarve (Portimão)", country="Portugal",
            laps=66, lap_length_km=4.653, base_lap_time_s=79.4, pit_lane_loss_s=21.4,
            high_speed_weight=0.36, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.18,
            tyre_abrasion=1.18, overtaking_difficulty=0.46, rain_probability=0.22, sc_probability=0.44, drs_zones=2,
            ideal_setup=CarSetup(70, 72, 64, 62, 54),
            svg_points=[(150, 460), (600, 460), (820, 370), (860, 220), (680, 140), (500, 220), (360, 160), (200, 240), (160, 360)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2020–2021",
        ),
        Circuit(
            id="sakhir-outer", slug="sakhir-outer", name="Bahrain International Circuit — Outer (Sakhir)", country="Bahrain",
            laps=87, lap_length_km=3.543, base_lap_time_s=55.4, pit_lane_loss_s=22.0,
            high_speed_weight=0.26, medium_speed_weight=0.10, low_speed_weight=0.16, power_weight=0.48,
            tyre_abrasion=1.16, overtaking_difficulty=0.32, rain_probability=0.04, sc_probability=0.58, drs_zones=3,
            ideal_setup=CarSetup(24, 22, 58, 64, 60),
            svg_points=[(150, 460), (660, 460), (850, 340), (820, 180), (560, 140), (320, 170), (150, 290)],
            fia_grade="Grade 1", category="F1_2000_2025", f1_years="2020 (GP Sakhir)",
        ),
        # =====================================================================
        # 4. FIA GRADE 1 CIRCUITS (ELIGIBLE FOR F1 — NO GP IN 2000–2026)
        # =====================================================================
        Circuit(
            id="motorland-aragon", slug="motorland-aragon", name="MotorLand Aragón (Alcañiz)", country="Spain",
            laps=58, lap_length_km=5.345, base_lap_time_s=86.8, pit_lane_loss_s=21.2,
            high_speed_weight=0.34, medium_speed_weight=0.26, low_speed_weight=0.16, power_weight=0.24,
            tyre_abrasion=1.22, overtaking_difficulty=0.42, rain_probability=0.14, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 62, 60, 54),
            svg_points=[(140, 440), (560, 460), (860, 410), (820, 240), (640, 150), (460, 210), (340, 140), (190, 220), (150, 330)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="buriram", slug="buriram", name="Chang International Circuit (Buriram)", country="Thailand",
            laps=67, lap_length_km=4.554, base_lap_time_s=77.4, pit_lane_loss_s=20.4,
            high_speed_weight=0.28, medium_speed_weight=0.22, low_speed_weight=0.20, power_weight=0.30,
            tyre_abrasion=1.18, overtaking_difficulty=0.38, rain_probability=0.40, sc_probability=0.42, drs_zones=3,
            ideal_setup=CarSetup(54, 56, 58, 56, 60),
            svg_points=[(140, 450), (700, 450), (860, 350), (740, 230), (540, 260), (620, 150), (340, 150), (200, 260), (150, 360)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="kuwait", slug="kuwait", name="Kuwait Motor Town", country="Kuwait",
            laps=55, lap_length_km=5.609, base_lap_time_s=92.6, pit_lane_loss_s=21.8,
            high_speed_weight=0.36, medium_speed_weight=0.26, low_speed_weight=0.14, power_weight=0.24,
            tyre_abrasion=1.28, overtaking_difficulty=0.44, rain_probability=0.03, sc_probability=0.38, drs_zones=2,
            ideal_setup=CarSetup(64, 66, 62, 62, 54),
            svg_points=[(150, 450), (620, 470), (850, 370), (870, 210), (700, 140), (520, 210), (380, 150), (210, 230), (160, 350)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="dubai", slug="dubai", name="Dubai Autodrome (GP Circuit)", country="UAE",
            laps=57, lap_length_km=5.390, base_lap_time_s=89.2, pit_lane_loss_s=21.4,
            high_speed_weight=0.32, medium_speed_weight=0.30, low_speed_weight=0.16, power_weight=0.22,
            tyre_abrasion=1.20, overtaking_difficulty=0.48, rain_probability=0.03, sc_probability=0.40, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 60, 58, 56),
            svg_points=[(140, 440), (520, 470), (820, 400), (860, 240), (710, 150), (500, 180), (360, 260), (230, 180), (150, 310)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="igora-drive", slug="igora-drive", name="Igora Drive (Saint Petersburg)", country="Russia",
            laps=59, lap_length_km=5.183, base_lap_time_s=85.2, pit_lane_loss_s=21.0,
            high_speed_weight=0.38, medium_speed_weight=0.26, low_speed_weight=0.14, power_weight=0.22,
            tyre_abrasion=1.16, overtaking_difficulty=0.44, rain_probability=0.34, sc_probability=0.46, drs_zones=2,
            ideal_setup=CarSetup(66, 68, 64, 62, 54),
            svg_points=[(150, 460), (560, 460), (830, 380), (860, 220), (680, 130), (490, 200), (350, 150), (190, 230), (150, 360)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="moscow-raceway", slug="moscow-raceway", name="Moscow Raceway", country="Russia",
            laps=77, lap_length_km=3.955, base_lap_time_s=73.4, pit_lane_loss_s=19.8,
            high_speed_weight=0.20, medium_speed_weight=0.30, low_speed_weight=0.28, power_weight=0.22,
            tyre_abrasion=1.08, overtaking_difficulty=0.56, rain_probability=0.32, sc_probability=0.42, drs_zones=2,
            ideal_setup=CarSetup(74, 76, 56, 54, 62),
            svg_points=[(160, 450), (620, 460), (830, 370), (780, 220), (580, 150), (440, 250), (300, 180), (170, 300)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (FIA Grade 1)",
        ),
        Circuit(
            id="hanoi", slug="hanoi", name="Hanoi Street Circuit", country="Vietnam",
            laps=55, lap_length_km=5.613, base_lap_time_s=95.8, pit_lane_loss_s=22.2,
            high_speed_weight=0.24, medium_speed_weight=0.22, low_speed_weight=0.22, power_weight=0.32,
            tyre_abrasion=0.94, overtaking_difficulty=0.44, rain_probability=0.44, sc_probability=0.72, drs_zones=3,
            ideal_setup=CarSetup(50, 48, 54, 52, 64),
            svg_points=[(120, 460), (720, 460), (880, 370), (840, 200), (600, 140), (460, 240), (320, 160), (180, 260), (140, 360)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (Cancelado 2020 · Grade 1)",
        ),
        Circuit(
            id="fiorano", slug="fiorano", name="Pista di Fiorano (Maranello)", country="Italy",
            laps=102, lap_length_km=2.997, base_lap_time_s=58.6, pit_lane_loss_s=18.4,
            high_speed_weight=0.22, medium_speed_weight=0.32, low_speed_weight=0.32, power_weight=0.14,
            tyre_abrasion=1.10, overtaking_difficulty=0.80, rain_probability=0.24, sc_probability=0.42, drs_zones=1,
            ideal_setup=CarSetup(82, 84, 58, 56, 62),
            svg_points=[(160, 440), (540, 450), (760, 360), (660, 260), (820, 190), (640, 130), (420, 220), (260, 170), (160, 290)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="Sin GP oficial (Pista Test FIA Grade 1)",
        ),
        Circuit(
            id="jerez", slug="jerez", name="Circuito de Jerez – Ángel Nieto", country="Spain",
            laps=69, lap_length_km=4.428, base_lap_time_s=76.2, pit_lane_loss_s=20.6,
            high_speed_weight=0.30, medium_speed_weight=0.34, low_speed_weight=0.22, power_weight=0.14,
            tyre_abrasion=1.28, overtaking_difficulty=0.64, rain_probability=0.14, sc_probability=0.40, drs_zones=2,
            ideal_setup=CarSetup(76, 78, 62, 58, 56),
            svg_points=[(150, 450), (560, 460), (820, 380), (850, 240), (680, 150), (500, 230), (360, 160), (200, 250), (160, 360)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="1986–1997 (FIA Grade 1 · Sin GP 2000–2026)",
        ),
        Circuit(
            id="estoril", slug="estoril", name="Autódromo do Estoril", country="Portugal",
            laps=73, lap_length_km=4.182, base_lap_time_s=74.6, pit_lane_loss_s=20.2,
            high_speed_weight=0.32, medium_speed_weight=0.28, low_speed_weight=0.20, power_weight=0.20,
            tyre_abrasion=1.18, overtaking_difficulty=0.52, rain_probability=0.24, sc_probability=0.44, drs_zones=2,
            ideal_setup=CarSetup(68, 70, 62, 60, 56),
            svg_points=[(140, 460), (640, 460), (840, 360), (800, 200), (600, 150), (460, 240), (320, 170), (170, 280)],
            fia_grade="Grade 1", category="GRADE_1_NON_F1", f1_years="1984–1996 (FIA Grade 1 · Sin GP 2000–2026)",
        ),
        # =====================================================================
        # 4. NORTH AMERICAN OVALS (USA & CANADA — INDY 500 + SUPERSPEEDWAYS / SHORT TRACKS)
        # =====================================================================
        Circuit(
            id="indianapolis-oval", slug="indianapolis-oval", name="Indianapolis Motor Speedway (Oval · Indy 500)", country="USA",
            laps=200, lap_length_km=4.023, base_lap_time_s=40.2, pit_lane_loss_s=24.5,
            high_speed_weight=0.52, medium_speed_weight=0.06, low_speed_weight=0.02, power_weight=0.40,
            tyre_abrasion=1.18, overtaking_difficulty=0.28, rain_probability=0.0, sc_probability=0.72, drs_zones=0,
            ideal_setup=CarSetup(18, 16, 78, 82, 32),
            svg_points=[(200, 440), (800, 440), (880, 390), (880, 170), (800, 120), (200, 120), (120, 170), (120, 390)],
            fia_grade="Oval (F1 1950–1960 · IndyCar)", category="OVAL_NA", f1_years="1950–1960 (Indy 500 · Mundial F1)",
        ),
        Circuit(
            id="daytona-oval", slug="daytona-oval", name="Daytona International Speedway (Tri-Oval)", country="USA",
            laps=120, lap_length_km=4.023, base_lap_time_s=43.5, pit_lane_loss_s=24.0,
            high_speed_weight=0.48, medium_speed_weight=0.04, low_speed_weight=0.02, power_weight=0.46,
            tyre_abrasion=1.12, overtaking_difficulty=0.18, rain_probability=0.0, sc_probability=0.78, drs_zones=0,
            ideal_setup=CarSetup(14, 12, 82, 86, 28),
            svg_points=[(240, 415), (500, 465), (760, 415), (890, 320), (870, 180), (740, 125), (260, 125), (130, 180), (110, 320)],
            fia_grade="Superspeedway Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Tri-oval 2.5 mi (31°)",
        ),
        Circuit(
            id="talladega", slug="talladega", name="Talladega Superspeedway", country="USA",
            laps=115, lap_length_km=4.281, base_lap_time_s=45.4, pit_lane_loss_s=24.8,
            high_speed_weight=0.46, medium_speed_weight=0.04, low_speed_weight=0.02, power_weight=0.48,
            tyre_abrasion=1.06, overtaking_difficulty=0.15, rain_probability=0.0, sc_probability=0.80, drs_zones=0,
            ideal_setup=CarSetup(12, 10, 84, 88, 26),
            svg_points=[(210, 410), (500, 475), (790, 410), (900, 310), (880, 170), (750, 115), (250, 115), (120, 170), (100, 310)],
            fia_grade="Superspeedway Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Tri-oval 2.66 mi (33°)",
        ),
        Circuit(
            id="pocono", slug="pocono", name="Pocono Raceway (Tricky Triangle)", country="USA",
            laps=125, lap_length_km=4.023, base_lap_time_s=42.8, pit_lane_loss_s=23.6,
            high_speed_weight=0.44, medium_speed_weight=0.14, low_speed_weight=0.04, power_weight=0.38,
            tyre_abrasion=1.14, overtaking_difficulty=0.30, rain_probability=0.0, sc_probability=0.66, drs_zones=0,
            ideal_setup=CarSetup(24, 22, 74, 76, 38),
            svg_points=[(160, 440), (520, 450), (840, 440), (875, 390), (760, 270), (620, 140), (540, 120), (350, 230), (140, 370)],
            fia_grade="Triangle Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Triángulo 2.5 mi (IndyCar/NASCAR)",
        ),
        Circuit(
            id="michigan", slug="michigan", name="Michigan International Speedway", country="USA",
            laps=125, lap_length_km=3.219, base_lap_time_s=34.2, pit_lane_loss_s=22.4,
            high_speed_weight=0.50, medium_speed_weight=0.06, low_speed_weight=0.02, power_weight=0.42,
            tyre_abrasion=1.10, overtaking_difficulty=0.22, rain_probability=0.0, sc_probability=0.62, drs_zones=0,
            ideal_setup=CarSetup(20, 18, 78, 80, 32),
            svg_points=[(240, 420), (500, 455), (760, 420), (880, 330), (860, 190), (740, 130), (260, 130), (140, 190), (120, 330)],
            fia_grade="Superspeedway Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · D-oval 2.0 mi (18°)",
        ),
        Circuit(
            id="texas-oval", slug="texas-oval", name="Texas Motor Speedway (Fort Worth)", country="USA",
            laps=150, lap_length_km=2.414, base_lap_time_s=26.4, pit_lane_loss_s=21.6,
            high_speed_weight=0.52, medium_speed_weight=0.10, low_speed_weight=0.02, power_weight=0.36,
            tyre_abrasion=1.22, overtaking_difficulty=0.26, rain_probability=0.0, sc_probability=0.68, drs_zones=0,
            ideal_setup=CarSetup(28, 26, 76, 78, 36),
            svg_points=[(230, 405), (380, 455), (620, 455), (770, 405), (875, 305), (845, 180), (720, 130), (280, 130), (155, 180), (125, 305)],
            fia_grade="Quad-Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Quad-oval 1.5 mi (IndyCar/NASCAR)",
        ),
        Circuit(
            id="homestead", slug="homestead", name="Homestead-Miami Speedway", country="USA",
            laps=150, lap_length_km=2.414, base_lap_time_s=27.2, pit_lane_loss_s=21.5,
            high_speed_weight=0.48, medium_speed_weight=0.16, low_speed_weight=0.02, power_weight=0.34,
            tyre_abrasion=1.36, overtaking_difficulty=0.28, rain_probability=0.0, sc_probability=0.58, drs_zones=0,
            ideal_setup=CarSetup(32, 30, 74, 72, 38),
            svg_points=[(260, 435), (740, 435), (855, 370), (880, 280), (855, 190), (740, 125), (260, 125), (145, 190), (120, 280), (145, 370)],
            fia_grade="Speedway Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · 1.5 mi progresivo (IndyCar/NASCAR)",
        ),
        Circuit(
            id="gateway", slug="gateway", name="World Wide Technology Raceway (Gateway)", country="USA",
            laps=160, lap_length_km=2.012, base_lap_time_s=25.8, pit_lane_loss_s=21.2,
            high_speed_weight=0.38, medium_speed_weight=0.28, low_speed_weight=0.06, power_weight=0.28,
            tyre_abrasion=1.18, overtaking_difficulty=0.40, rain_probability=0.0, sc_probability=0.64, drs_zones=0,
            ideal_setup=CarSetup(44, 46, 68, 66, 44),
            svg_points=[(240, 420), (720, 445), (860, 380), (885, 280), (850, 175), (720, 120), (250, 170), (145, 225), (130, 300), (155, 370)],
            fia_grade="Asymmetric Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · 1.25 mi asimétrico (IndyCar)",
        ),
        Circuit(
            id="milwaukee", slug="milwaukee", name="Milwaukee Mile", country="USA",
            laps=190, lap_length_km=1.633, base_lap_time_s=22.4, pit_lane_loss_s=20.4,
            high_speed_weight=0.34, medium_speed_weight=0.34, low_speed_weight=0.08, power_weight=0.24,
            tyre_abrasion=1.28, overtaking_difficulty=0.38, rain_probability=0.0, sc_probability=0.60, drs_zones=0,
            ideal_setup=CarSetup(52, 54, 64, 62, 46),
            svg_points=[(240, 425), (760, 425), (865, 365), (880, 280), (865, 195), (760, 135), (240, 135), (135, 195), (120, 280), (135, 365)],
            fia_grade="Historic Mile Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Milla plana clásica (1903 · IndyCar)",
        ),
        Circuit(
            id="phoenix-oval", slug="phoenix-oval", name="Phoenix Raceway (Avondale Oval)", country="USA",
            laps=190, lap_length_km=1.609, base_lap_time_s=21.6, pit_lane_loss_s=20.2,
            high_speed_weight=0.36, medium_speed_weight=0.30, low_speed_weight=0.08, power_weight=0.26,
            tyre_abrasion=1.22, overtaking_difficulty=0.36, rain_probability=0.0, sc_probability=0.62, drs_zones=0,
            ideal_setup=CarSetup(50, 52, 66, 64, 46),
            svg_points=[(250, 430), (740, 430), (860, 360), (875, 260), (790, 155), (610, 135), (460, 195), (260, 145), (140, 215), (135, 345)],
            fia_grade="Dogleg Mile Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · 1.0 mi con dogleg (IndyCar/NASCAR)",
        ),
        Circuit(
            id="iowa", slug="iowa", name="Iowa Speedway (Newton)", country="USA",
            laps=210, lap_length_km=1.439, base_lap_time_s=18.8, pit_lane_loss_s=19.8,
            high_speed_weight=0.38, medium_speed_weight=0.32, low_speed_weight=0.08, power_weight=0.22,
            tyre_abrasion=1.34, overtaking_difficulty=0.34, rain_probability=0.0, sc_probability=0.66, drs_zones=0,
            ideal_setup=CarSetup(58, 60, 66, 64, 48),
            svg_points=[(270, 415), (500, 450), (730, 415), (855, 330), (840, 200), (720, 140), (280, 140), (160, 200), (145, 330)],
            fia_grade="Short Track Oval", category="OVAL_NA", f1_years="Óvalo EE. UU. · Short track 0.875 mi (IndyCar)",
        ),
        Circuit(
            id="sanair", slug="sanair", name="Sanair Super Speedway (Saint-Pie)", country="Canada",
            laps=200, lap_length_km=1.329, base_lap_time_s=21.2, pit_lane_loss_s=19.6,
            high_speed_weight=0.30, medium_speed_weight=0.36, low_speed_weight=0.12, power_weight=0.22,
            tyre_abrasion=1.20, overtaking_difficulty=0.44, rain_probability=0.0, sc_probability=0.64, drs_zones=0,
            ideal_setup=CarSetup(60, 62, 62, 60, 50),
            svg_points=[(210, 435), (500, 445), (790, 435), (835, 385), (700, 250), (545, 125), (455, 125), (300, 250), (165, 385)],
            fia_grade="Tri-Oval (CART)", category="OVAL_NA", f1_years="Óvalo Canadá (Quebec) · CART IndyCar 1984–1986",
        ),
        Circuit(
            id="jukasa", slug="jukasa", name="Jukasa Motor Speedway (Cayuga)", country="Canada",
            laps=200, lap_length_km=1.006, base_lap_time_s=17.4, pit_lane_loss_s=19.0,
            high_speed_weight=0.28, medium_speed_weight=0.38, low_speed_weight=0.14, power_weight=0.20,
            tyre_abrasion=1.24, overtaking_difficulty=0.42, rain_probability=0.0, sc_probability=0.68, drs_zones=0,
            ideal_setup=CarSetup(66, 68, 60, 58, 52),
            svg_points=[(280, 425), (720, 425), (835, 360), (850, 280), (835, 200), (720, 135), (280, 135), (165, 200), (150, 280), (165, 360)],
            fia_grade="Short Track Oval", category="OVAL_NA", f1_years="Óvalo Canadá (Ontario) · 0.625 mi (15° peralte)",
        ),
        Circuit(
            id="delaware-speedway", slug="delaware-speedway", name="Delaware Speedway (Ontario)", country="Canada",
            laps=200, lap_length_km=0.805, base_lap_time_s=16.2, pit_lane_loss_s=18.5,
            high_speed_weight=0.20, medium_speed_weight=0.42, low_speed_weight=0.20, power_weight=0.18,
            tyre_abrasion=1.26, overtaking_difficulty=0.48, rain_probability=0.0, sc_probability=0.70, drs_zones=0,
            ideal_setup=CarSetup(72, 74, 58, 56, 56),
            svg_points=[(300, 415), (700, 415), (815, 355), (830, 280), (815, 205), (700, 145), (300, 145), (185, 205), (170, 280), (185, 355)],
            fia_grade="Half-Mile Oval", category="OVAL_NA", f1_years="Óvalo Canadá (Ontario) · Media milla (1952)",
        ),
    ]


CIRCUIT_SECTOR_LANDMARKS: dict[str, tuple[str, str, str]] = {
    # 1. Calendario F1 2025-2026 (24)
    "bahrain": (
        "la frenada de la curva 1 (Michael Schumacher)",
        "la bajada ciega de la curva 10",
        "la salida de la curva 14 hacia la recta principal",
    ),
    "jeddah": (
        "las rápidas enlazadas del primer sector",
        "la curva peraltada 13",
        "la horquilla de la curva 27 y la recta de meta",
    ),
    "melbourne": (
        "la chicane de las curvas 1 y 2 (Jones–Brabham)",
        "la rápida chicane de las curvas 9 y 10 (Clark)",
        "la zona técnica de Ascari hacia la recta principal",
    ),
    "suzuka": (
        "las enlazadas de las Eses y Dunlop",
        "la horquilla de la curva 11 y Spoon",
        "la mítica 130R y la chicane Casio",
    ),
    "shanghai": (
        "el interminable caracol de las curvas 1 a 3",
        "las enlazadas medias de las curvas 7 y 8",
        "el final de la larguísima recta trasera y la horquilla de la curva 14",
    ),
    "miami": (
        "la rápida sucesión del primer sector alrededor del estadio",
        "la chicane lenta bajo la autopista (curvas 14 y 15)",
        "el final de la recta trasera hacia la horquilla de la curva 17",
    ),
    "monaco": (
        "la frenada de Sainte Dévote y la subida de Beau Rivage",
        "la horquilla de Fairmont, Portier y el Túnel",
        "la chicane del Puerto, la Piscina y La Rascasse",
    ),
    "montreal": (
        "las enlazadas de Senna (curvas 1 y 2)",
        "la chicane de las curvas 8 y 9",
        "la horquilla de L'Épingle y el Muro de los Campeones",
    ),
    "barcelona": (
        "la frenada de Elf y el curvón Renault (curva 3)",
        "la curva de Campsa y la zona del Estadio",
        "la rápida curva 14 hacia la recta principal",
    ),
    "spielberg": (
        "la subida hacia la curva 1 (Niki Lauda)",
        "la frenada en ascenso de la curva 3 (Remus) y la curva 4",
        "las rápidas curvas 9 y 10 (Rindt) hacia meta",
    ),
    "silverstone": (
        "Abbey, Farm y el complejo de Brooklands–Luffield",
        "Copse y las míticas Maggotts–Becketts",
        "la recta de Hangar, Stowe y la chicane de Club",
    ),
    "hungaroring": (
        "la frenada de la curva 1 y la bajada de la curva 2",
        "la rápida curva 4 (Mansell) y la chicane intermedia",
        "las curvas finales enlazadas hacia la recta de meta",
    ),
    "spa": (
        "la subida de Eau Rouge–Raidillon y la recta de Kemmel",
        "el doble vértice de Pouhon y Campus",
        "Blanchimont y la chicane de la Parada del Autobús",
    ),
    "zandvoort": (
        "la horquilla de Tarzan y la curva peraltada Hugenholtz",
        "las dunas de Scheivlak y Mastersbocht",
        "la chicane Hans Ernst y el peralte final de Arie Luyendyk",
    ),
    "monza": (
        "la frenada de la chicane de Rettifilo y la Curva Grande",
        "la Variante della Roggia y las dos curvas de Lesmo",
        "la Variante Ascari y la Parabólica (Curva Alboreto)",
    ),
    "baku": (
        "las frenadas de 90 grados entre las curvas 1 y 3",
        "la estrecha subida del Castillo (curva 8)",
        "la rapidísima recta de 2.2 km rumbo a meta",
    ),
    "singapore": (
        "las enlazadas de Sheares y el puente de Anderson",
        "la horquilla de la curva 7 (Memorial) y el tramo urbano",
        "la nueva recta trasera y las curvas finales bajo los focos",
    ),
    "austin": (
        "la empinada frenada de la curva 1 y las Eses",
        "la horquilla de la curva 11 y la recta trasera",
        "la frenada de la curva 12 y el triple vértice de la curva 17",
    ),
    "mexico": (
        "la frenada al final de la recta de 1.2 km (curvas 1 a 3)",
        "las rápidas Eses del segundo sector",
        "el paso por el Estadio Foro Sol y la curva Peraltada",
    ),
    "interlagos": (
        "la S de Senna y la bajada de Curva do Sol",
        "Descida do Lago, Ferradura y Pinheirinho",
        "Junção y la subida a fondo de Subida dos Boxes",
    ),
    "las-vegas": (
        "las curvas iniciales junto al paddock y la Esfera",
        "la rápida chicane del sector intermedio",
        "el Strip de Las Vegas y la fuerte frenada de la curva 14",
    ),
    "lusail": (
        "la frenada de la curva 1 y las curvas rápidas iniciales",
        "el encadenado de alta velocidad del segundo sector",
        "el triple vértice a derechas (curvas 12–14) y la recta principal",
    ),
    "abu-dhabi": (
        "la curva 1 y el sector rápido hacia la horquilla de la curva 5",
        "las dos rectas de DRS y la curva peraltada Marsa (curva 9)",
        "la zona técnica del Hotel W y la salida a meta",
    ),
    "madring": (
        "la salida de la recta de IFEMA y las enlazadas del primer sector",
        "la curva peraltada Monumental del recinto ferial",
        "el tramo urbano técnico final hacia la meta de Madrid",
    ),
    # 2. Históricos F1 2000-2025 (16)
    "imola": (
        "la chicane de Tamburello y Villeneuve",
        "la horquilla de Tosa, Piratella y Acque Minerali",
        "la Variante Alta y la doble curva de Rivazza",
    ),
    "sepang": (
        "el complejo inicial de Pangkor Laut (curvas 1 y 2)",
        "las rápidas enlazadas de las curvas 5 y 6",
        "las dos rectas paralelas y la horquilla final de la curva 15",
    ),
    "hockenheim": (
        "la rapidísima Nordkurve y la aceleración hacia la curva 2",
        "la curva Parabólica y la frenada de la Spitzkehre",
        "la entrada al Motodrom, la Sachs-Kurve y Südkurve",
    ),
    "nurburgring": (
        "el complejo técnico del Mercedes-Arena",
        "la bajada de la Dunlop-Kehre y la S de Schumacher",
        "la chicane NGK y la curva final Coca-Cola",
    ),
    "magny-cours": (
        "la curva rápida de Estoril y la horquilla de Adélaïde",
        "Nürburgring y el rapidísimo paso por 180° e Imola",
        "el complejo de Château d'Eau y la chicane del Lycée",
    ),
    "indianapolis": (
        "la frenada de la curva 1 al final de la recta de meta",
        "el revirado infield interior del Speedway",
        "la doble curva de acceso al peralte 1 del óvalo hacia meta",
    ),
    "istanbul": (
        "la bajada ciega de la curva 1 y las curvas 3 y 4",
        "el legendario cuádruple vértice de la curva 8",
        "la recta trasera y la chicane lenta de las curvas 12 a 14",
    ),
    "fuji": (
        "la frenada de la curva 1 al final de la recta de 1.5 km",
        "el curvón rápido 100R y la horquilla de Coca-Cola",
        "el técnico tercer sector bajo la silueta del Monte Fuji",
    ),
    "valencia-street": (
        "las frenadas iniciales junto a la dársena del puerto",
        "el paso por el puente levadizo y la recta de la marina",
        "la secuencia rápida junto a la playa y la horquilla final",
    ),
    "yeongam": (
        "las tres grandes rectas y fuertes frenadas del primer sector",
        "las rápidas enlazadas del segundo sector",
        "el tramo técnico final junto al puerto de Yeongam",
    ),
    "buddh": (
        "la subida de la curva 3 y la recta trasera de 1.2 km",
        "el rápido encadenado parabólico de las curvas 10 y 11",
        "las curvas técnicas finales hacia la recta principal",
    ),
    "sochi": (
        "la larga aceleración de la curva 2 y el interminable curvón 3",
        "las curvas de 90 grados del Parque Olímpico",
        "la zona técnica del tercer sector rumbo a meta",
    ),
    "paul-ricard": (
        "las enlazadas de la S de la Verrerie",
        "la recta del Mistral con su chicane norte",
        "la rapidísima curva de Signes y el doble vértice de Beausset",
    ),
    "mugello": (
        "San Donato y las enlazadas de Luco–Poggio Secco",
        "Casanova–Savelli y las vertiginosas Arrabbiata 1 y 2",
        "Correntaio, Biondetti y la salida de Bucine",
    ),
    "portimao": (
        "la bajada de Primeira y la rápida curva 3",
        "la subida ciega de la curva 5 y el tobogán de Portimão",
        "el curvón rápido de Galp hacia la recta de meta",
    ),
    "sakhir-outer": (
        "la frenada de la curva 1 y la aceleración hacia la curva 4",
        "el rapidísimo sector exterior con la chicane ciega",
        "la salida de la curva 11 hacia la recta de meta",
    ),
    # 3. FIA Grado 1 sin GP oficial 2000-2026 (10)
    "motorland-aragon": (
        "la frenada de la curva 1 y las enlazadas técnicas iniciales",
        "el sacacorchos inverso de las curvas 8 y 9",
        "el muro de piedra, la recta de 1 km y la curva final",
    ),
    "buriram": (
        "la frenada de la curva 1 y la recta hacia la curva 3",
        "el encadenado rápido del segundo sector",
        "la zona técnica interior y la horquilla de la curva 12",
    ),
    "kuwait": (
        "las rápidas curvas iniciales del trazado de Tilke",
        "el sector técnico intermedio con cambios de rasante",
        "la recta trasera y la fuerte frenada final hacia meta",
    ),
    "dubai": (
        "la rápida secuencia inicial y la curva 4",
        "el técnico tramo interior y la horquilla del segundo sector",
        "la salida del estadio y la recta de meta del autódromo",
    ),
    "igora-drive": (
        "las rápidas bajadas y frenadas del primer sector",
        "el encadenado fluido con desnivel del segundo sector",
        "la ampliación técnica final hacia la recta principal",
    ),
    "moscow-raceway": (
        "las curvas enlazadas iniciales y la frenada de la curva 4",
        "el tramo técnico de media velocidad del sector central",
        "la recta trasera de casi 1 km y la horquilla final",
    ),
    "hanoi": (
        "las dos horquillas iniciales del trazado urbano",
        "la larguísima recta trasera de 1.5 km",
        "las rápidas eses finales inspiradas en Suzuka",
    ),
    "fiorano": (
        "la frenada de la curva 1 y el paso bajo el puente",
        "la horquilla de la curva 5 y la curva rápida del test",
        "la chicane final de Maranello hacia los boxes de Ferrari",
    ),
    "jerez": (
        "Expo '92, Michelin y la rápida Sito Pons",
        "Dry Sack (curva 6) y las rápidas Crivillé y Ferrari",
        "el último sector técnico y la horquilla Jorge Lorenzo",
    ),
    "estoril": (
        "la frenada de la curva 1 y la rápida curva VIP",
        "la subida técnica de la Chicane y el sector interior",
        "la famosa Parabólica Ayrton Senna rumbo a meta",
    ),
    # 4. Óvalos de EE. UU. y Canadá (14)
    "indianapolis-oval": (
        "la curva 1 y la corta recta entre 1 y 2",
        "la larguísima recta opuesta y la entrada a la curva 3",
        "la salida de la curva 4 hacia la Yard of Bricks",
    ),
    "daytona-oval": (
        "el peralte de 31° de las curvas 1 y 2",
        "la recta trasera Superstretch al rebufo",
        "el peralte de las curvas 3 y 4 rumbo al tri-óvalo de meta",
    ),
    "talladega": (
        "los 33° de peralte de las curvas 1 y 2 en pelotón",
        "la interminable recta opuesta de Alabama",
        "la salida de la curva 4 hacia el tri-óvalo final",
    ),
    "pocono": (
        "la curva 1 inspirada en Trenton Speedway",
        "la rapidísima Tunnel Turn (curva 2) y la recta Long Pond",
        "la plana y exigente curva 3 hacia la recta principal",
    ),
    "michigan": (
        "el rapidísimo peralte de 18° en las curvas 1 y 2",
        "la recta opuesta en pleno rebufo",
        "la curva 4 rumbo al D-óvalo de meta",
    ),
    "texas-oval": (
        "el peralte de 20° en las curvas 1 y 2",
        "la recta opuesta de Fort Worth",
        "las rápidas curvas 3 y 4 hacia el quad-óvalo de meta",
    ),
    "homestead": (
        "las curvas 1 y 2 con peralte progresivo",
        "la recta trasera junto al muro exterior",
        "las curvas 3 y 4 buscando la línea alta hacia meta",
    ),
    "gateway": (
        "las cerradas curvas 1 y 2 de radio corto",
        "la recta opuesta de Madison",
        "las amplias y rápidas curvas 3 y 4 hacia meta",
    ),
    "milwaukee": (
        "las planas curvas 1 y 2 de la histórica milla",
        "la recta opuesta buscando tracción",
        "las curvas 3 y 4 pegados al muro de hormigón",
    ),
    "phoenix-oval": (
        "las cerradas curvas 1 y 2 de Avondale",
        "el característico dogleg de la recta opuesta",
        "las curvas 3 y 4 hacia la línea de meta",
    ),
    "iowa": (
        "las peraltadas curvas 1 y 2 del short track",
        "la corta recta opuesta en tráfico denso",
        "las curvas 3 y 4 saliendo hacia el D-óvalo de Newton",
    ),
    "sanair": (
        "la curva 1 del tri-óvalo de Quebec",
        "la exigente curva 2 en el vértice superior",
        "la curva 3 acelerando hacia la recta principal de Saint-Pie",
    ),
    "jukasa": (
        "las peraltadas curvas 1 y 2 de 15° en Cayuga",
        "la recta trasera del short track canadiense",
        "las curvas 3 y 4 saliendo pegados a meta",
    ),
    "delaware-speedway": (
        "las técnicas curvas 1 y 2 de la media milla de Ontario",
        "la breve recta trasera buscando hueco",
        "las curvas 3 y 4 en el giro final hacia la meta",
    ),
}


def _attach_landmarks(catalog: list[Circuit]) -> list[Circuit]:
    for circ in catalog:
        if circ.slug in CIRCUIT_SECTOR_LANDMARKS:
            circ.sector_landmarks = CIRCUIT_SECTOR_LANDMARKS[circ.slug]
    return catalog


CIRCUITS_CATALOG: list[Circuit] = _attach_landmarks(_build_catalog())
CIRCUITS_BY_SLUG: dict[str, Circuit] = {c.slug: c for c in CIRCUITS_CATALOG}


def get_circuit(slug: str) -> Circuit | None:
    return CIRCUITS_BY_SLUG.get(slug.lower().strip())


def match_circuit_by_name(name: str, country: str = "") -> Circuit:
    """Fuzzy match an external API circuit name/country onto the real 64-track offline catalog."""
    hay = f"{name} {country}".lower()
    # Order specific track names BEFORE generic country names so multi-venue countries resolve accurately
    keywords: list[tuple[str, str]] = [
        # Bahrain (Outer vs GP)
        ("outer", "sakhir-outer"), ("sakhir outer", "sakhir-outer"),
        ("bahrain", "bahrain"), ("sakhir", "bahrain"),
        # Saudi Arabia
        ("jeddah", "jeddah"), ("saudi", "jeddah"),
        # Australia
        ("melbourne", "melbourne"), ("albert park", "melbourne"), ("australia", "melbourne"),
        # Japan (Fuji vs Suzuka)
        ("fuji", "fuji"), ("oyama", "fuji"),
        ("suzuka", "suzuka"), ("japan", "suzuka"),
        # China
        ("shanghai", "shanghai"), ("china", "shanghai"),
        # USA (15 tracks: 4 F1 road/street + 11 ovals — order oval variants before road/city names!)
        ("indianapolis oval", "indianapolis-oval"), ("indianapolis 500", "indianapolis-oval"), ("indy 500", "indianapolis-oval"), ("brickyard", "indianapolis-oval"),
        ("indianapolis", "indianapolis"), ("indy", "indianapolis"),
        ("daytona", "daytona-oval"),
        ("talladega", "talladega"),
        ("pocono", "pocono"),
        ("michigan", "michigan"),
        ("texas", "texas-oval"), ("fort worth", "texas-oval"),
        ("homestead", "homestead"),
        ("gateway", "gateway"), ("world wide technology", "gateway"), ("madison", "gateway"),
        ("milwaukee", "milwaukee"),
        ("phoenix", "phoenix-oval"), ("avondale", "phoenix-oval"),
        ("iowa", "iowa"), ("newton", "iowa"),
        ("miami", "miami"),
        ("vegas", "las-vegas"),
        ("americas", "austin"), ("cota", "austin"), ("austin", "austin"),
        # Italy (4 tracks)
        ("mugello", "mugello"), ("tuscany", "mugello"), ("scarperia", "mugello"),
        ("fiorano", "fiorano"), ("maranello", "fiorano"),
        ("imola", "imola"), ("emilia", "imola"), ("enzo", "imola"), ("san marino", "imola"),
        ("monza", "monza"),
        # Monaco
        ("monaco", "monaco"), ("monte carlo", "monaco"),
        # Canada (4 tracks: 3 ovals + Montreal GP)
        ("sanair", "sanair"), ("saint-pie", "sanair"),
        ("jukasa", "jukasa"), ("cayuga", "jukasa"),
        ("delaware", "delaware-speedway"),
        ("villeneuve", "montreal"), ("montreal", "montreal"), ("canada", "montreal"),
        # Spain (5 tracks)
        ("madring", "madring"), ("madrid", "madring"), ("ifema", "madring"),
        ("valencia", "valencia-street"),
        ("jerez", "jerez"),
        ("aragon", "motorland-aragon"), ("aragón", "motorland-aragon"), ("alcaniz", "motorland-aragon"), ("alcañiz", "motorland-aragon"), ("motorland", "motorland-aragon"),
        ("catalunya", "barcelona"), ("barcelona", "barcelona"), ("montmelo", "barcelona"), ("spain", "barcelona"),
        # France (2 tracks)
        ("magny", "magny-cours"), ("nevers", "magny-cours"),
        ("paul ricard", "paul-ricard"), ("ricard", "paul-ricard"), ("castellet", "paul-ricard"), ("france", "paul-ricard"),
        # Germany (2 tracks)
        ("nurburgring", "nurburgring"), ("nürburgring", "nurburgring"), ("eifel", "nurburgring"), ("nürburg", "nurburgring"),
        ("hockenheim", "hockenheim"), ("germany", "hockenheim"),
        # Austria
        ("red bull ring", "spielberg"), ("a1-ring", "spielberg"), ("spielberg", "spielberg"), ("austria", "spielberg"), ("styria", "spielberg"),
        # United Kingdom
        ("silverstone", "silverstone"), ("british", "silverstone"), ("uk", "silverstone"),
        # Hungary
        ("hungaroring", "hungaroring"), ("budapest", "hungaroring"), ("hungary", "hungaroring"),
        # Belgium
        ("spa", "spa"), ("francorchamps", "spa"), ("belgium", "spa"),
        # Netherlands
        ("zandvoort", "zandvoort"), ("netherlands", "zandvoort"),
        # Portugal (2 tracks)
        ("portimao", "portimao"), ("portimão", "portimao"), ("algarve", "portimao"),
        ("estoril", "estoril"), ("portugal", "portimao"),
        # Turkey
        ("istanbul", "istanbul"), ("turkey", "istanbul"), ("türkiye", "istanbul"),
        # Azerbaijan
        ("baku", "baku"), ("azerbaijan", "baku"),
        # Russia (3 tracks)
        ("igora", "igora-drive"), ("petersburg", "igora-drive"),
        ("moscow", "moscow-raceway"),
        ("sochi", "sochi"), ("russia", "sochi"),
        # Singapore
        ("marina bay", "singapore"), ("singapore", "singapore"),
        # Mexico
        ("rodr", "mexico"), ("mexico", "mexico"),
        # Brazil
        ("interlagos", "interlagos"), ("carlos pace", "interlagos"), ("sao paulo", "interlagos"), ("são paulo", "interlagos"), ("brazil", "interlagos"),
        # Qatar
        ("losail", "lusail"), ("lusail", "lusail"), ("qatar", "lusail"),
        # UAE (2 tracks)
        ("dubai", "dubai"),
        ("yas marina", "abu-dhabi"), ("abu dhabi", "abu-dhabi"), ("uae", "abu-dhabi"),
        # Kuwait
        ("kuwait", "kuwait"),
        # Malaysia
        ("sepang", "sepang"), ("malaysia", "sepang"),
        # South Korea
        ("yeongam", "yeongam"), ("korea", "yeongam"),
        # India
        ("buddh", "buddh"), ("noida", "buddh"), ("india", "buddh"),
        # Thailand
        ("buriram", "buriram"), ("chang", "buriram"), ("thailand", "buriram"),
        # Vietnam
        ("hanoi", "hanoi"), ("vietnam", "hanoi"),
    ]
    for kw, slug in keywords:
        if kw in hay:
            return CIRCUITS_BY_SLUG[slug]
    # Fallback deterministically across processes using stable CRC32
    idx = (zlib.crc32(hay.encode("utf-8")) & 0xFFFF_FFFF) % len(CIRCUITS_CATALOG)
    return CIRCUITS_CATALOG[idx]

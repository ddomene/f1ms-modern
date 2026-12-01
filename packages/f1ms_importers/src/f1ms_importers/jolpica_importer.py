"""Real & Historical Formula 1 season importer via Jolpica-F1 API with rich offline fallback presets."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import httpx
from f1ms_engine.models import (
    CarSpec,
    Circuit,
    Driver,
    EngineeringDept,
    EraPreset,
    HeadOfAero,
    PitCrew,
    PowerUnitSpec,
    RaceEngineer,
    ScoutingDept,
    SponsorContract,
    SportingDirector,
    Team,
    TechnicalChief,
)

from f1ms_importers.circuits_catalog import (
    CIRCUITS_BY_SLUG,
    CIRCUITS_CATALOG,
    match_circuit_by_name,
)

JOLPICA_BASE_URL = "https://api.jolpi.ca/ergast/f1"


@dataclass(slots=True)
class ImportedSeasonBundle:
    season_year: int
    source: str  # "jolpica-f1" | "offline-preset"
    era: EraPreset
    teams: list[Team]
    calendar: list[dict[str, Any]]  # round, gp_name, circuit_slug, is_sprint
    warnings: list[str] = field(default_factory=list)


def _era_for_year(year: int) -> EraPreset:
    if year < 2000:
        return EraPreset.F1_1990S
    if year < 2010:
        return EraPreset.F1_2000S
    if year < 2022:
        return EraPreset.F1_2010S
    return EraPreset.F1_2024_2026


def _make_full_team(
    code: str,
    name: str,
    color: str,
    supplier: str,
    is_works: bool,
    car_lvl: float,
    pu_lvl: float,
    drivers_spec: list[tuple[str, str, int, str, int, int]],
    staff_names: tuple[str, str, str, str, str],
    budget: int = 50_000_000,
) -> Team:
    drivers: list[Driver] = []
    for seat_idx, (dcode, dname, num, nat, age, ovr) in enumerate(drivers_spec, start=1):
        seat = seat_idx if seat_idx <= 2 else 0
        drivers.append(
            Driver(
                id=f"{code.lower()}-{dcode.lower()}",
                code=dcode,
                name=dname,
                number=num,
                nationality=nat,
                age=age,
                potential=min(98, ovr + (6 if age <= 24 else 2)),
                seat=seat,
                qua=max(60, min(98, ovr + 1)),
                pac=max(60, min(98, ovr)),
                ovt=max(60, min(98, ovr - 1)),
                def_rating=max(60, min(98, ovr - 1)),
                tyr=max(60, min(98, ovr)),
                wet=max(60, min(98, ovr - 1)),
                str_start=max(60, min(98, ovr)),
                con=max(60, min(98, ovr)),
                fbk=max(60, min(98, ovr - 1)),
                salary_usd=max(1_000_000, int((ovr - 65) * 450_000)),
            )
        )

    tc_name, aero_name, sd_name, re1_name, re2_name = staff_names
    staff_lvl = int(max(65, min(95, car_lvl)))
    return Team(
        id=f"team-{code.lower()}",
        code=code,
        name=name,
        primary_color=color,
        budget_usd=budget,
        drivers=drivers,
        technical_chief=TechnicalChief(
            tc_name, chassis_skill=staff_lvl, suspension_skill=staff_lvl, integration_skill=staff_lvl, reliability_skill=staff_lvl, leadership=staff_lvl
        ),
        head_of_aero=HeadOfAero(
            aero_name, high_speed_aero=staff_lvl, low_speed_aero=staff_lvl, drs_efficiency=staff_lvl, dirty_air_control=max(65, staff_lvl - 2), quality_control=staff_lvl
        ),
        sporting_director=SportingDirector(
            sd_name, pit_ops=staff_lvl, strategy_rules=staff_lvl, training_skill=staff_lvl, fatigue_management=max(65, staff_lvl - 2)
        ),
        race_engineers=[
            RaceEngineer(re1_name, assigned_seat=1, setup_feedback=staff_lvl, communication=staff_lvl, race_management=staff_lvl, driver_affinity=76.0),
            RaceEngineer(re2_name, assigned_seat=2, setup_feedback=max(65, staff_lvl - 1), communication=staff_lvl, race_management=staff_lvl, driver_affinity=72.0),
        ],
        engineering=EngineeringDept(engineers_count=20 + int((car_lvl - 75) // 4), design_speed=staff_lvl, manufacturing_efficiency=staff_lvl),
        scouting=ScoutingDept(scouts_count=4, reach=staff_lvl, report_speed=staff_lvl, accuracy=staff_lvl, negotiation=staff_lvl),
        pit_crew=PitCrew(base_stop_time_s=round(max(2.15, 3.15 - (car_lvl - 70) * 0.035), 2), error_rate=round(max(0.015, 0.065 - (car_lvl - 70) * 0.0015), 4)),
        car=CarSpec(
            front_wing=car_lvl, rear_wing=car_lvl, floor=car_lvl + 0.5, sidepods=car_lvl - 0.5, chassis=car_lvl, suspension=car_lvl
        ),
        power_unit=PowerUnitSpec(
            supplier_name=supplier, is_works_manufacturer=is_works, ice=pu_lvl, turbo=pu_lvl, ers=pu_lvl, gearbox=pu_lvl, reliability=min(94.0, pu_lvl + 2.0)
        ),
        sponsors=[
            SponsorContract(f"{name} Global Partner", 1_400_000, "BOTH_POINTS" if car_lvl >= 84 else "Q3_APPEARANCE", 1_800_000),
            SponsorContract("Apex Telemetry", 850_000, "PODIUM" if car_lvl >= 86 else "TOP5", 1_500_000),
        ],
    )


def get_offline_season_preset(season_year: int = 2025) -> ImportedSeasonBundle:
    """Return a rich offline season bundle (2025 modern, 2005 V10 classic, or 1998 golden era)."""
    if season_year <= 1999:
        teams = [
            _make_full_team("MCL", "West McLaren Mercedes", "#c0c0c0", "Mercedes", True, 91, 91,
                [("HAK", "Mika Häkkinen", 8, "FIN", 29, 93), ("COU", "David Coulthard", 7, "GBR", 27, 86)],
                ("Adrian Newey", "Neil Oatley", "Ron Dennis", "Mark Slade", "Phil Prew"), 65_000_000),
            _make_full_team("FER", "Scuderia Ferrari Marlboro", "#dc0000", "Ferrari", True, 89, 90,
                [("MSC", "Michael Schumacher", 3, "GER", 29, 97), ("IRV", "Eddie Irvine", 4, "GBR", 32, 83)],
                ("Ross Brawn", "Rory Byrne", "Jean Todt", "Luca Baldisserri", "Andrea Stella"), 68_000_000),
            _make_full_team("WIL", "Winfield Williams", "#cc0000", "Mecachrome", False, 83, 82,
                [("VIL", "Jacques Villeneuve", 1, "CAN", 27, 88), ("FRE", "Heinz-Harald Frentzen", 2, "GER", 30, 84)],
                ("Patrick Head", "Geoff Willis", "Frank Williams", "Jock Clear", "Sam Michael"), 52_000_000),
            _make_full_team("JOR", "Benson & Hedges Jordan", "#f5c518", "Mugen-Honda", False, 82, 84,
                [("HIL", "Damon Hill", 9, "GBR", 37, 86), ("RSC", "Ralf Schumacher", 10, "GER", 22, 83)],
                ("Mike Gascoyne", "Gary Anderson", "Eddie Jordan", "Dino Toso", "Rob Smedley"), 48_000_000),
            _make_full_team("BEN", "Mild Seven Benetton", "#00a8e8", "Playlife", False, 80, 80,
                [("FIS", "Giancarlo Fisichella", 5, "ITA", 25, 85), ("WUR", "Alexander Wurz", 6, "AUT", 24, 80)],
                ("Pat Symonds", "Nick Wirth", "David Richards", "Alan Permane", "Simon Rennie"), 46_000_000),
        ]
        slugs = [
            "melbourne", "interlagos", "imola", "barcelona", "monaco", "montreal",
            "magny-cours", "silverstone", "spielberg", "hockenheim", "hungaroring",
            "spa", "monza", "nurburgring", "suzuka",
        ]
        calendar = [{"round": i + 1, "gp_name": f"GP {CIRCUITS_BY_SLUG[s].country}", "circuit_slug": s, "is_sprint": False} for i, s in enumerate(slugs)]
        return ImportedSeasonBundle(1998, "offline-preset", EraPreset.F1_1990S, teams, calendar)

    if 2000 <= season_year <= 2009:
        teams = [
            _make_full_team("REN", "Mild Seven Renault F1", "#00a8e8", "Renault", True, 91, 90,
                [("ALO", "Fernando Alonso", 5, "ESP", 23, 95), ("FIS", "Giancarlo Fisichella", 6, "ITA", 32, 84)],
                ("Bob Bell", "Dino Toso", "Flavio Briatore", "Rod Nelson", "Alan Permane"), 64_000_000),
            _make_full_team("MCL", "Team McLaren Mercedes", "#9ca3af", "Mercedes", True, 92, 88,
                [("RAI", "Kimi Räikkönen", 9, "FIN", 25, 95), ("MON", "Juan Pablo Montoya", 10, "COL", 29, 89)],
                ("Adrian Newey", "Peter Prodromou", "Martin Whitmarsh", "Mark Slade", "Phil Prew"), 66_000_000),
            _make_full_team("FER", "Scuderia Ferrari", "#dc0000", "Ferrari", True, 86, 90,
                [("MSC", "Michael Schumacher", 1, "GER", 36, 95), ("BAR", "Rubens Barrichello", 2, "BRA", 32, 86)],
                ("Ross Brawn", "Aldo Costa", "Jean Todt", "Chris Dyer", "Jock Clear"), 68_000_000),
            _make_full_team("TOY", "Panasonic Toyota Racing", "#ef4444", "Toyota", True, 84, 86,
                [("TRU", "Jarno Trulli", 16, "ITA", 30, 85), ("RSC", "Ralf Schumacher", 17, "GER", 29, 84)],
                ("Mike Gascoyne", "Pascal Vasselon", "Tsutomu Tomita", "Gianluca Pisanello", "Francesco Nenci"), 60_000_000),
            _make_full_team("WIL", "BMW WilliamsF1 Team", "#1d4ed8", "BMW", True, 82, 88,
                [("WEB", "Mark Webber", 7, "AUS", 28, 86), ("HEI", "Nick Heidfeld", 8, "GER", 27, 84)],
                ("Sam Michael", "Loïc Bigois", "Frank Williams", "Ciaron Pilbeam", "Dave Robson"), 56_000_000),
            _make_full_team("BAR", "Lucky Strike BAR Honda", "#e5e7eb", "Honda", True, 82, 84,
                [("BUT", "Jenson Button", 3, "GBR", 25, 88), ("SAT", "Takuma Sato", 4, "JPN", 28, 79)],
                ("Geoff Willis", "Willem Toet", "Gil de Ferran", "Andrew Shovlin", "Jock Clear"), 54_000_000),
        ]
        slugs = [
            "melbourne", "sepang", "bahrain", "imola", "barcelona", "monaco", "nurburgring",
            "montreal", "indianapolis", "magny-cours", "silverstone", "hockenheim",
            "hungaroring", "istanbul", "monza", "spa", "interlagos", "suzuka", "shanghai",
        ]
        calendar = [{"round": i + 1, "gp_name": f"GP {CIRCUITS_BY_SLUG[s].country}", "circuit_slug": s, "is_sprint": False} for i, s in enumerate(slugs)]
        return ImportedSeasonBundle(2005, "offline-preset", EraPreset.F1_2000S, teams, calendar)

    # Modern 2025/2026 full 10-team grid
    teams = [
        _make_full_team("MCL", "McLaren Formula 1 Team", "#ff8000", "Mercedes", False, 91, 90,
            [("NOR", "Lando Norris", 4, "GBR", 25, 92), ("PIA", "Oscar Piastri", 81, "AUS", 23, 90), ("OWE", "Pato O'Ward", 29, "MEX", 25, 78)],
            ("Rob Marshall", "Peter Prodromou", "Andrea Stella", "Will Joseph", "Tom Stallard"), 65_000_000),
        _make_full_team("FER", "Scuderia Ferrari HP", "#dc0000", "Ferrari", True, 90, 90,
            [("LEC", "Charles Leclerc", 16, "MON", 27, 93), ("HAM", "Lewis Hamilton", 44, "GBR", 40, 91), ("ZHO", "Zhou Guanyu", 24, "CHN", 25, 77)],
            ("Loïc Serra", "Diego Tondi", "Diego Ioverno", "Bryan Bozzi", "Riccardo Adami"), 68_000_000),
        _make_full_team("RBR", "Oracle Red Bull Racing", "#1e3a8a", "Red Bull Ford", True, 89, 89,
            [("VER", "Max Verstappen", 1, "NED", 27, 96), ("TSU", "Yuki Tsunoda", 22, "JPN", 24, 83), ("LIN", "Arvid Lindblad", 40, "GBR", 18, 76)],
            ("Pierre Waché", "Enrico Balbo", "Stephen Knowles", "Gianpiero Lambiase", "Richard Wood"), 67_000_000),
        _make_full_team("MER", "Mercedes-AMG PETRONAS", "#00d2be", "Mercedes", True, 87, 90,
            [("RUS", "George Russell", 63, "GBR", 27, 90), ("ANT", "Kimi Antonelli", 12, "ITA", 18, 82), ("BOT", "Valtteri Bottas", 77, "FIN", 35, 81)],
            ("James Allison", "Jarrod Murphy", "Ron Meadows", "Marcus Dudley", "Peter Bonnington"), 66_000_000),
        _make_full_team("AST", "Aston Martin Aramco", "#006f62", "Honda", False, 83, 88,
            [("ALO", "Fernando Alonso", 14, "ESP", 43, 91), ("STR", "Lance Stroll", 18, "CAN", 26, 78), ("DRU", "Felipe Drugovich", 34, "BRA", 24, 77)],
            ("Adrian Newey", "Eric Blandin", "Andy Stevenson", "Andrew Vizard", "Gary Gannon"), 60_000_000),
        _make_full_team("WIL", "Atlassian Williams Racing", "#005aff", "Mercedes", False, 81, 90,
            [("SAI", "Carlos Sainz", 55, "ESP", 30, 89), ("ALB", "Alex Albon", 23, "THA", 28, 85), ("BRO", "Luke Browning", 46, "GBR", 23, 74)],
            ("Pat Fry", "Adam Kenyon", "Sven Smeets", "Gaetan Jego", "James Urwin"), 52_000_000),
        _make_full_team("ALP", "BWT Alpine F1 Team", "#ec4899", "Renault", True, 80, 83,
            [("GAS", "Pierre Gasly", 10, "FRA", 29, 85), ("COL", "Franco Colapinto", 43, "ARG", 21, 80), ("ARO", "Paul Aron", 50, "EST", 21, 75)],
            ("David Sanchez", "Joe Burnell", "Julian Rouse", "John Howard", "Stuart Barlow"), 50_000_000),
        _make_full_team("HAA", "MoneyGram Haas F1 Team", "#94a3b8", "Ferrari", False, 79, 89,
            [("OCO", "Esteban Ocon", 31, "FRA", 28, 84), ("BEA", "Oliver Bearman", 87, "GBR", 19, 81), ("HIR", "Ryo Hirakawa", 51, "JPN", 30, 74)],
            ("Andrea De Zordo", "Davide Paganelli", "Mark Lowe", "Laura Mueller", "Ronan O'Hare"), 46_000_000),
        _make_full_team("VCB", "Visa Cash App Racing Bulls", "#2563eb", "Red Bull Ford", False, 79, 89,
            [("LAW", "Liam Lawson", 30, "NZL", 23, 82), ("HAD", "Isack Hadjar", 6, "FRA", 20, 80), ("IWA", "Ayumu Iwasa", 41, "JPN", 23, 75)],
            ("Tim Goss", "Guillaume Cattelani", "Alan Permane", "Ernesto Desiderio", "Pierre Hamelin"), 47_000_000),
        _make_full_team("SAU", "Stake F1 Team Kick Sauber", "#22c55e", "Ferrari", False, 76, 88,
            [("HUL", "Nico Hülkenberg", 27, "GER", 37, 85), ("BOR", "Gabriel Bortoleto", 5, "BRA", 20, 80), ("POU", "Théo Pourchaire", 98, "FRA", 21, 76)],
            ("James Key", "Stefan Ströhlein", "Beat Zehnder", "Steven Petrik", "Jose Manuel Lopez"), 45_000_000),
    ]
    sprint_slugs = {"shanghai", "miami", "spa", "austin", "interlagos", "lusail"}
    base_tracks = list(CIRCUITS_CATALOG[:24])
    if season_year >= 2026:
        # 2026 F1 calendar introduces Madring (Madrid) in place of Imola
        base_tracks = [CIRCUITS_BY_SLUG["madring"] if c.slug == "imola" else c for c in base_tracks]
    calendar = [
        {
            "round": idx + 1,
            "gp_name": (
                "Gran Premio de Madrid"
                if c.slug == "madring"
                else f"Gran Premio de {c.country}"
            ),
            "circuit_slug": c.slug,
            "is_sprint": c.slug in sprint_slugs,
        }
        for idx, c in enumerate(base_tracks)
    ]
    return ImportedSeasonBundle(season_year, "offline-preset", _era_for_year(season_year), teams, calendar)


_PALETTE = [
    "#dc0000", "#ff8000", "#1e3a8a", "#00d2be", "#006f62",
    "#005aff", "#ec4899", "#22c55e", "#eab308", "#94a3b8",
    "#a855f7", "#14b8a6",
]


async def import_season_from_jolpica(season_year: int, timeout_s: float = 10.0) -> ImportedSeasonBundle:
    """Import any historical or modern F1 season (1950-present) via Jolpica-F1 API with graceful fallback."""
    warnings: list[str] = []
    try:
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            sched_resp = await client.get(f"{JOLPICA_BASE_URL}/{season_year}.json")
            standings_resp = await client.get(f"{JOLPICA_BASE_URL}/{season_year}/driverStandings.json")
            if sched_resp.status_code != 200 or standings_resp.status_code != 200:
                raise RuntimeError(f"Jolpica HTTP {sched_resp.status_code}/{standings_resp.status_code}")

            races = sched_resp.json()["MRData"]["RaceTable"]["Races"]
            lists = standings_resp.json()["MRData"]["StandingsTable"]["StandingsLists"]
            driver_standings = lists[0]["DriverStandings"] if lists else []

            if not races or not driver_standings:
                raise RuntimeError("La temporada solicitada aún no contiene datos completos en Jolpica-F1.")

            # Group drivers by constructor
            by_team: dict[str, dict[str, Any]] = {}
            max_pts = max((float(ds.get("points", 0) or 0) for ds in driver_standings), default=1.0) or 1.0

            for ds in driver_standings:
                drv_data = ds["Driver"]
                cons_list = ds.get("Constructors", [])
                if not cons_list:
                    continue
                cons = cons_list[-1]
                cid = cons["constructorId"]
                cname = cons["name"]
                pts = float(ds.get("points", 0) or 0)
                ratio = pts / max_pts
                ovr = int(round(72 + ratio * 23))

                code = (drv_data.get("code") or drv_data["familyName"][:3]).upper()
                full_name = f"{drv_data['givenName']} {drv_data['familyName']}"
                num = int(drv_data.get("permanentNumber") or ds.get("position") or 99)
                nat = (drv_data.get("nationality") or "INT")[:3].upper()
                dob = drv_data.get("dateOfBirth", "1995-01-01")
                age = max(18, min(48, season_year - int(dob[:4])))

                bucket = by_team.setdefault(
                    cid,
                    {"name": cname, "pts": 0.0, "drivers": []},
                )
                bucket["pts"] += pts
                if len(bucket["drivers"]) < 3:
                    bucket["drivers"].append((code, full_name, num, nat, age, ovr))

            teams: list[Team] = []
            sorted_cons = sorted(by_team.items(), key=lambda kv: -kv[1]["pts"])[:12]
            top_c_pts = sorted_cons[0][1]["pts"] if sorted_cons and sorted_cons[0][1]["pts"] > 0 else 1.0

            for idx, (cid, info) in enumerate(sorted_cons):
                if len(info["drivers"]) < 2:
                    # Pad second seat if historical entry only ran 1 car
                    info["drivers"].append((f"{cid[:2].upper()}2", f"{info['name']} Reserve", 90 + idx, "INT", 24, 72))
                c_ratio = info["pts"] / top_c_pts
                car_lvl = round(74.0 + c_ratio * 18.0, 1)
                pu_lvl = round(76.0 + c_ratio * 15.0, 1)
                tcode = "".join(ch for ch in info["name"].upper() if ch.isalnum())[:3]
                if any(t.code == tcode for t in teams):
                    tcode = f"{tcode[:2]}{idx}"
                teams.append(
                    _make_full_team(
                        code=tcode,
                        name=info["name"],
                        color=_PALETTE[idx % len(_PALETTE)],
                        supplier=info["name"],
                        is_works=(idx < 5),
                        car_lvl=car_lvl,
                        pu_lvl=pu_lvl,
                        drivers_spec=info["drivers"],
                        staff_names=(
                            f"Dir. Técnico {tcode}",
                            f"Jefe Aero {tcode}",
                            f"Dir. Deportivo {tcode}",
                            f"Ing. Carrera #1 {tcode}",
                            f"Ing. Carrera #2 {tcode}",
                        ),
                    )
                )

            calendar: list[dict[str, Any]] = []
            for r in races:
                c_info = r["Circuit"]
                matched: Circuit = match_circuit_by_name(
                    f"{r.get('raceName', '')} {c_info.get('circuitName', '')}",
                    c_info.get("Location", {}).get("country", ""),
                )
                calendar.append(
                    {
                        "round": int(r["round"]),
                        "gp_name": r["raceName"],
                        "circuit_slug": matched.slug,
                        "is_sprint": "Sprint" in r,
                    }
                )

            return ImportedSeasonBundle(
                season_year=season_year,
                source="jolpica-f1",
                era=_era_for_year(season_year),
                teams=teams,
                calendar=calendar,
                warnings=warnings,
            )
    except Exception as exc:
        fallback = get_offline_season_preset(season_year)
        fallback.warnings.append(
            f"Jolpica-F1 no disponible ({exc}); se ha cargado el preset offline equivalente."
        )
        return fallback

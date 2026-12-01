# 🏎️ F1MS Modern – Formula 1 Simulator & Championship Portal

<p>
  <a href="./README.md"><img src="https://flagcdn.com/24x18/es.png" alt="ES" width="24" height="18" /> <img src="https://img.shields.io/badge/Espa%C3%B1ol-0e75b6?style=flat-square" alt="Español" /></a>
  &nbsp;&nbsp;
  <a href="./README.fr.md"><img src="https://flagcdn.com/24x18/fr.png" alt="FR" width="24" height="18" /> <img src="https://img.shields.io/badge/Fran%C3%A7ais-0e75b6?style=flat-square" alt="Français" /></a>
</p>

![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white&style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688?logo=fastapi&logoColor=white&style=flat-square)
![React](https://img.shields.io/badge/React%20%2B%20TypeScript-Vite-61DAFB?logo=react&logoColor=0b1320&style=flat-square)
![Database](https://img.shields.io/badge/DB-SQLite%20%7C%20PostgreSQL%2016-336791?logo=postgresql&logoColor=white&style=flat-square)
![Integrity](https://img.shields.io/badge/Anti--Fraud-HMAC--SHA256-f59e0b?style=flat-square)
![Views](https://komarev.com/ghpvc/?username=ddomene&label=Views&color=0e75b6&style=flat-square)

> 🌐 This is the English translation. Application screenshots and the sample Grand Prix `.txt` extracts show the product's Spanish interface and generated output; all documentation and explanations are translated.

**F1MS Modern** is a complete platform for end-to-end Formula 1 team management and deterministic Grand Prix simulation. Inspired by the architecture of **ESMS Modern**, it combines a **pure deterministic Python engine**, an async **FastAPI REST/WebSocket API**, and a **Broadcast F1 Telemetry web portal built with React + TypeScript** (with vector `favicon.svg` + `favicon.ico` + `apple-touch-icon.png`), while preserving full import/export compatibility via `.txt` roster files and `*str.txt` strategy sheets.

---

## 📸 Web Portal Screenshots

### 🏆 World Championship (WDC / WCC) & Standings
![F1 2026 World Championship — WDC & WCC](docs/screenshots/01-championship-dashboard.png)

### 📺 2D Race Center (Live SVG Track Map, TV Timing Tower & HMAC-SHA256 Seal)
![2D Race Center — Telemetry & Timing Tower](docs/screenshots/02-race-center-2d.png)

### 🎛️ Pit Wall (`*str.txt`, 5-Parameter Setup & Race Engineer Feedback)
![Pit Wall — Setup & FP1–FP3 Feedback](docs/screenshots/03-pit-wall-strategy.png)

### 🏭 Factory & R&D (6 Car Parts, Per-Seat Power Unit, Cost Cap & ATR/CFD)
![Factory & R&D — Car Parts & Power Unit](docs/screenshots/04-factory-rd.png)

### 👥 Team, Technical Staff (7 Roles) & Pit Crew
![Team, Staff & Pit Crew Training](docs/screenshots/05-team-staff-pitcrew.png)

### 🌍 Admin · Real Catalog of 64 Circuits (F1 2000–2026 + FIA Grade 1 + 14 US / Canadian Ovals)
![Admin — Real Catalog of 64 Circuits & North American Ovals](docs/screenshots/06-admin-circuits-catalog.png)

---

## 🧩 Included Modules

| Module | Description |
| :--- | :--- |
| 🏆 **Championship (WDC / WCC)** | Simultaneous Drivers' and Constructors' World Championships, Standard/Sprint calendars, narrative commentary density selector (`Balanced` / `Exhaustive`), and flexible **Synchronous** or **Background (ARQ Worker)** execution with live polling |
| 📺 **2D Race Center** | **2D SVG track map with smooth Catmull-Rom splines, `S1/S2/S3` sector coloring, and real corner names**, WebSocket replay (`1x/2x/5x/Instant`), **interactive SVG lap-by-lap position evolution chart (`P1–P20`)**, **event filter pills** (`All`, `Overtakes`, `Pit Stops`, `Incidents / SC`, `Telemetry / FL`), TV Timing Tower, Stints, lapped cars (`+N Laps`), varied Editorial Chronicle (6 sections), `.txt` report, and **SHA-256 Security Seal** |
| 🎛️ **Pit Wall (`*str.txt`)** | 5-parameter car setup with live feedback from both **Race Engineers** during Free Practice (`0–100%`), visual **AST** rule builder (`ONCE`, `AND`, `OR`, `NOT`), `*str.txt` editor, lightweight loading without lap snapshots (`?include_snapshots=false`), and pre-session secrecy |
| 🏭 **Factory & R&D (PU)** | Design, Manufacturing, and Research for **6 car parts** and **4 Power Unit components**, **real lead-time deliveries (`gps_required`) with an *Upgrades in Pipeline* table**, dynamic per-seat PU wear (`laps × engine mode`), **Works vs. Customer** teams, **FIA Cost Cap**, **ATR/CFD** wind-tunnel hours, and allocation limits with grid penalties |
| 👥 **Team, Staff & Pit Crew** | 2 race drivers + reserve driver, **full 7-role technical staff**, progressive Driver–Engineer affinity, interactive **Pit Crew** training, and `.txt` export |
| 🔎 **Scouting & Finance** | **Scouting Team** to evaluate and sign drivers (`F2`/`F3`/free agents) and technical staff, plus treasury management and sponsor contracts |
| 🌍 **Admin · Season & Circuits** | Real catalog of **64 circuits** (`F1 2000–2026` + **FIA Grade 1** venues + **14 US/Canada Ovals** including Indy 500) with 2D SVG layouts and sector corner landmarks, **Jolpica-F1** importer (`1950–present`) + offline presets (`2026`, `2025`, `2005`, `1998`), historical Era presets, global validator with **Auto-Fix**, and **Season Rollover (`Rerater` + Regulation Change)** |
| 🔐 **Initial Setup & Auth Security** | One-time first `ADMIN` registration at `/setup-admin` with permanent **HTTP 404** lock, refresh-token rotation, and `jti` revocation + login rate-limiting synchronized via **Redis** (with automatic in-memory fallback) |

---

## 🏁 Full Circuit Catalog (64 2D Tracks)

Every circuit includes a full physics profile (high/medium/low-speed aero weights, power sensitivity, tire abrasion, overtaking difficulty, rain/SC probability, DRS zones, ideal setup), its **3 real corner landmarks per sector (`S1/S2/S3`)**, and smoothed 2D SVG geometry for the Race Center.

| Category | Code | Total | Description |
| :--- | :--- | :---: | :--- |
| 🟢 **F1 2025–2026 Calendar** | `F1_CURRENT` | **24** | All tracks on the current calendar, including **Madring (Madrid – IFEMA 2026+)** |
| 🔵 **Historic F1 2000–2025** | `F1_2000_2025` | **16** | Circuits that hosted Formula 1 Grands Prix between 2000 and 2025 (Imola, Sepang, Hockenheim, Istanbul, Fuji, Sakhir Outer, etc.) |
| 🟡 **FIA Grade 1 Non-GP (2000–2026)** | `GRADE_1_NON_F1` | **10** | FIA Grade 1 licensed tracks eligible for F1 with no official GP in 2000–2026 (MotorLand Aragón, Jerez, Estoril, Fiorano, Buriram, etc.) |
| 🟣 **US / Canada Ovals** | `OVAL_NA` | **14** | **Indianapolis Oval (Indy 500 · F1 1950–1960)** + 10 US ovals and 3 paved Canadian ovals (with slipstream physics and no DRS) |

### 🟢 F1 2025–2026 Calendar (24 circuits · `F1_CURRENT`)

| # | Slug | Circuit | Country | Laps | Length | DRS | F1 Years |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 1 | `bahrain` | Bahrain International Circuit (Sakhir) | Bahrain | 57 | 5.412 km | 3 | 2004–2010, 2012–2026 |
| 2 | `jeddah` | Jeddah Corniche Circuit | Saudi Arabia | 50 | 6.174 km | 3 | 2021–2026 |
| 3 | `melbourne` | Albert Park Circuit (Melbourne) | Australia | 58 | 5.278 km | 4 | 1996–2019, 2022–2026 |
| 4 | `suzuka` | Suzuka International Racing Course | Japan | 53 | 5.807 km | 1 | 1987–2006, 2009–2019, 2022–2026 |
| 5 | `shanghai` | Shanghai International Circuit | China | 56 | 5.451 km | 2 | 2004–2019, 2024–2026 |
| 6 | `miami` | Miami International Autodrome | USA | 57 | 5.412 km | 3 | 2022–2026 |
| 7 | `monaco` | Circuit de Monaco (Monte Carlo) | Monaco | 78 | 3.337 km | 1 | 1950, 1955–2019, 2021–2026 |
| 8 | `montreal` | Circuit Gilles-Villeneuve (Montreal) | Canada | 70 | 4.361 km | 3 | 1978–2008, 2010–2019, 2022–2026 |
| 9 | `barcelona` | Circuit de Barcelona-Catalunya | Spain | 66 | 4.657 km | 2 | 1991–2026 |
| 10 | `spielberg` | Red Bull Ring (Spielberg) | Austria | 71 | 4.318 km | 3 | 1997–2003, 2014–2026 |
| 11 | `silverstone` | Silverstone Circuit | United Kingdom | 52 | 5.891 km | 2 | 1950–2026 |
| 12 | `hungaroring` | Hungaroring (Budapest) | Hungary | 70 | 4.381 km | 2 | 1986–2026 |
| 13 | `spa` | Circuit de Spa-Francorchamps | Belgium | 44 | 7.004 km | 2 | 1950–2026 |
| 14 | `zandvoort` | Circuit Zandvoort | Netherlands | 72 | 4.259 km | 2 | 1952–1985, 2021–2026 |
| 15 | `monza` | Autodromo Nazionale Monza | Italy | 53 | 5.793 km | 2 | 1950–2026 |
| 16 | `baku` | Baku City Circuit | Azerbaijan | 51 | 6.003 km | 2 | 2016–2019, 2021–2026 |
| 17 | `singapore` | Marina Bay Street Circuit | Singapore | 62 | 4.940 km | 4 | 2008–2019, 2022–2026 |
| 18 | `austin` | Circuit of the Americas (Austin) | USA | 56 | 5.513 km | 2 | 2012–2019, 2021–2026 |
| 19 | `mexico` | Autódromo Hermanos Rodríguez | Mexico | 71 | 4.304 km | 3 | 1963–1992, 2015–2019, 2021–2026 |
| 20 | `interlagos` | Autódromo José Carlos Pace (Interlagos) | Brazil | 71 | 4.309 km | 2 | 1973–2019, 2021–2026 |
| 21 | `las-vegas` | Las Vegas Strip Circuit | USA | 50 | 6.201 km | 2 | 2023–2026 |
| 22 | `lusail` | Lusail International Circuit (Qatar) | Qatar | 57 | 5.419 km | 1 | 2021, 2023–2026 |
| 23 | `abu-dhabi` | Yas Marina Circuit (Abu Dhabi) | UAE | 58 | 5.281 km | 2 | 2009–2026 |
| 24 | `madring` | Madring (Circuito de Madrid – IFEMA) | Spain | 57 | 5.414 km | 2 | 2026+ |

### 🔵 Historic F1 2000–2025 (16 circuits · `F1_2000_2025`)

| # | Slug | Circuit | Country | Laps | Length | DRS | F1 Years |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 25 | `imola` | Autodromo Enzo e Dino Ferrari (Imola) | Italy | 63 | 4.909 km | 1 | 1980–2006, 2020–2025 |
| 26 | `sepang` | Sepang International Circuit | Malaysia | 56 | 5.543 km | 2 | 1999–2017 |
| 27 | `hockenheim` | Hockenheimring | Germany | 67 | 4.574 km | 3 | 1970–2006, 2008–2019 |
| 28 | `nurburgring` | Nürburgring GP-Strecke | Germany | 60 | 5.148 km | 2 | 1984–2007, 2009, 2011, 2020 |
| 29 | `magny-cours` | Circuit de Nevers Magny-Cours | France | 70 | 4.411 km | 2 | 1991–2008 |
| 30 | `indianapolis` | Indianapolis Motor Speedway (Road Course) | USA | 73 | 4.192 km | 2 | 2000–2007 |
| 31 | `istanbul` | Intercity Istanbul Park | Turkey | 58 | 5.338 km | 2 | 2005–2011, 2020–2021 |
| 32 | `fuji` | Fuji Speedway | Japan | 67 | 4.563 km | 1 | 1976–1977, 2007–2008 |
| 33 | `valencia-street` | Valencia Street Circuit | Spain | 57 | 5.419 km | 2 | 2008–2012 |
| 34 | `yeongam` | Korea International Circuit (Yeongam) | South Korea | 55 | 5.615 km | 2 | 2010–2013 |
| 35 | `buddh` | Buddh International Circuit (Greater Noida) | India | 60 | 5.125 km | 2 | 2011–2013 |
| 36 | `sochi` | Sochi Autodrom | Russia | 53 | 5.848 km | 2 | 2014–2021 |
| 37 | `paul-ricard` | Circuit Paul Ricard (Le Castellet) | France | 53 | 5.842 km | 2 | 1971–1990, 2018–2022 |
| 38 | `mugello` | Autodromo Internazionale del Mugello | Italy | 59 | 5.245 km | 1 | 2020 |
| 39 | `portimao` | Autódromo Internacional do Algarve (Portimão) | Portugal | 66 | 4.653 km | 2 | 2020–2021 |
| 40 | `sakhir-outer` | Bahrain International Circuit — Outer (Sakhir) | Bahrain | 87 | 3.543 km | 3 | 2020 (Sakhir GP) |

### 🟡 FIA Grade 1 Without Official GP in 2000–2026 (10 circuits · `GRADE_1_NON_F1`)

| # | Slug | Circuit | Country | Laps | Length | DRS | Notes / License |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 41 | `motorland-aragon` | MotorLand Aragón (Alcañiz) | Spain | 58 | 5.345 km | 2 | No official GP (FIA Grade 1) |
| 42 | `buriram` | Chang International Circuit (Buriram) | Thailand | 67 | 4.554 km | 3 | No official GP (FIA Grade 1) |
| 43 | `kuwait` | Kuwait Motor Town | Kuwait | 55 | 5.609 km | 2 | No official GP (FIA Grade 1) |
| 44 | `dubai` | Dubai Autodrome (GP Circuit) | UAE | 57 | 5.390 km | 2 | No official GP (FIA Grade 1) |
| 45 | `igora-drive` | Igora Drive (Saint Petersburg) | Russia | 59 | 5.183 km | 2 | No official GP (FIA Grade 1) |
| 46 | `moscow-raceway` | Moscow Raceway | Russia | 77 | 3.955 km | 2 | No official GP (FIA Grade 1) |
| 47 | `hanoi` | Hanoi Street Circuit | Vietnam | 55 | 5.613 km | 3 | No official GP (Canceled 2020 · Grade 1) |
| 48 | `fiorano` | Pista di Fiorano (Maranello) | Italy | 102 | 2.997 km | 1 | No official GP (FIA Grade 1 Test Track) |
| 49 | `jerez` | Circuito de Jerez – Ángel Nieto | Spain | 69 | 4.428 km | 2 | 1986–1997 (FIA Grade 1 · No GP 2000–2026) |
| 50 | `estoril` | Autódromo do Estoril | Portugal | 73 | 4.182 km | 2 | 1984–1996 (FIA Grade 1 · No GP 2000–2026) |

### 🟣 US & Canadian Ovals (14 circuits · `OVAL_NA`)

| # | Slug | Circuit | Country | Laps | Length | DRS | Type / History |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 51 | `indianapolis-oval` | Indianapolis Motor Speedway (Oval · Indy 500) | USA | 200 | 4.023 km | 0 | 1950–1960 (Indy 500 · F1 World Championship) |
| 52 | `daytona-oval` | Daytona International Speedway (Tri-Oval) | USA | 120 | 4.023 km | 0 | 2.5 mi tri-oval (31° banking) |
| 53 | `talladega` | Talladega Superspeedway | USA | 115 | 4.281 km | 0 | 2.66 mi tri-oval (33° banking) |
| 54 | `pocono` | Pocono Raceway (Tricky Triangle) | USA | 125 | 4.023 km | 0 | 2.5 mi triangle (IndyCar/NASCAR) |
| 55 | `michigan` | Michigan International Speedway | USA | 125 | 3.219 km | 0 | 2.0 mi D-oval (18° banking) |
| 56 | `texas-oval` | Texas Motor Speedway (Fort Worth) | USA | 150 | 2.414 km | 0 | 1.5 mi quad-oval (IndyCar/NASCAR) |
| 57 | `homestead` | Homestead-Miami Speedway | USA | 150 | 2.414 km | 0 | 1.5 mi progressive banking (IndyCar/NASCAR) |
| 58 | `gateway` | World Wide Technology Raceway (Gateway) | USA | 160 | 2.012 km | 0 | 1.25 mi egg-shaped oval (IndyCar) |
| 59 | `milwaukee` | Milwaukee Mile | USA | 190 | 1.633 km | 0 | Classic flat 1-mile oval (1903 · IndyCar) |
| 60 | `phoenix-oval` | Phoenix Raceway (Avondale Oval) | USA | 190 | 1.609 km | 0 | 1.0 mi oval with *dogleg* (IndyCar/NASCAR) |
| 61 | `iowa` | Iowa Speedway (Newton) | USA | 210 | 1.439 km | 0 | 0.875 mi short track (IndyCar) |
| 62 | `sanair` | Sanair Super Speedway (Saint-Pie) | Canada | 200 | 1.329 km | 0 | Quebec tri-oval · CART IndyCar 1984–1986 |
| 63 | `jukasa` | Jukasa Motor Speedway (Cayuga) | Canada | 200 | 1.006 km | 0 | Ontario short track · 0.625 mi (15° banking) |
| 64 | `delaware-speedway` | Delaware Speedway (Ontario) | Canada | 200 | 0.805 km | 0 | Paved half-mile oval in Ontario (1952) |

---

## 👥 Complete Team Structure (7 Specialized Roles)

- **2 Race Drivers (+ Reserve)**: 9 attributes (`Qua`, `Pac`, `Ovt`, `Def`, `Tyr`, `Wet`, `Str`, `Con`, `Fbk`), age, potential, morale, and contract.
- **Technical Chief**: oversees overall technical development and mechanical design (**Chassis** and **Suspension**).
- **Head of Aerodynamics**: oversees aerodynamic design and quality control (**Front Wing**, **Rear Wing**, **Floor**, and **Sidepods**).
- **Sporting Director**: trackside operations and management/training of the **Pit Crew** (`Speed`, `Safety`, `Balanced`, `Recovery`).
- **2 Race Engineers** *(1 per driver)*: deliver 5-parameter Setup feedback during Free Practice (`FP1–FP3`) and coordinate race strategy and pit stops with progressive Driver–Engineer affinity.
- **Engineering Team**: designs, manufactures, and researches parts while managing **ATR (Wind Tunnel)** hours, **CFD**, and the **FIA Cost Cap**.
- **Scouting Team**: scouts drivers and technical staff, revealing true ratings and unlocking signings.
- **Pit Crew**: trainable between Grands Prix to balance base pit-stop time, error rate, and accumulated fatigue.

---

## 📄 How to Play: Real `.txt` File Extracts (Full GP Workflow)

At its core, **F1MS Modern** (a direct heir to the classic **ESMS** ecosystem) revolves around human-readable, editable, and cryptographically verifiable `.txt` files. Everything can be managed either from the web portal or by importing/exporting `.txt` files directly.

### 1. Team Roster (`mcl.txt`) — Car, Power Unit, Staff & Drivers

```plaintext
# F1MS MODERN TEAM ROSTER (MCL)
TEAM MCL | McLaren Formula 1 Team | COLOR #ff8000 | BUDGET 65000000
PU Mercedes | WORKS NO | ICE 90.0 TURBO 90.0 ERS 90.0 GBX 90.0 REL 92.0
CAR FW 91.0 RW 91.0 FLR 91.5 SPD 90.5 CHS 91.0 SUS 91.0

STAFF
TECHNICAL_CHIEF   | Rob Marshall           | OVR 91.0
HEAD_OF_AERO      | Peter Prodromou        | OVR 90.6
SPORTING_DIRECTOR | Andrea Stella          | OVR 90.5
RACE_ENGINEER_1   | Will Joseph            | OVR 91.0 | AFF 76
RACE_ENGINEER_2   | Tom Stallard           | OVR 90.7 | AFF 72
PIT_CREW          | Base 2.42s | Err 3.4% | Fat 15%

Seat Code  Name                  Num  Nat  Age  Qua  Pac  Ovt  Def  Tyr  Wet  Str  Con  Fbk
------------------------------------------------------------------------------------------------
C1   NOR   Lando Norris          4    GBR  25   93   92   91   91   92   91   92   92   91
C2   PIA   Oscar Piastri         81   AUS  23   91   90   89   89   90   89   90   90   89
RES  OWE   Pato O'Ward           29   MEX  25   79   78   77   77   78   77   78   78   77
```

**What does each block mean?**
- `PU ... | WORKS NO`: indicates whether the team is a **Works Manufacturer** (`WORKS YES`, able to develop ICE/Turbo/ERS/Gearbox) or a **Customer** (`WORKS NO`, limited to ERS maps, cooling, and reliability).
- `CAR FW RW FLR SPD CHS SUS`: performance (`20–100`) of the **6 car parts** (Front Wing, Rear Wing, Floor, Sidepods, Chassis, and Suspension).
- `STAFF` & `PIT_CREW`: the 7 technical staff roles, Race Engineer affinity (`AFF`), and pit crew status (base stop time, error rate, and fatigue).
- `C1 / C2 / RES`: the 2 race drivers + reserve driver with their **9 attributes** (`Qua` qualifying, `Pac` race pace, `Ovt` overtaking, `Def` defending, `Tyr` tire management, `Wet` wet weather, `Str` race starts, `Con` consistency, `Fbk` technical feedback).

---

### 2. Strategy & Setup Sheet (`mclstr.txt` · AST Language)

Before each session, every Team Principal submits their strategy under **pre-session secrecy** (hidden from rivals until the Grand Prix finishes):

```plaintext
TEAM MCL
CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 62,64,58,56,52
CAR 2 PIA | START_TYRE Soft   | PACE Push     | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,62,56,56,54

IF (SAFETY_CAR == TRUE OR VSC == TRUE) AND LAP >= 14 AND TYRE_WEAR >= 35 THEN ONCE PIT CAR 1 Hard
IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 1 Inter
IF TYRE_WEAR >= 72 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 2 Hard
IF TEAMMATE_BEHIND == TRUE AND GAP_BEHIND <= 0.8 AND PACE_DIFF >= 0.4 THEN ONCE TEAM_ORDER Swap
```

**What does each line control?**
- `CAR 1 / CAR 2`: starting tire compound (`Soft/Medium/Hard/Inter/Wet`), initial pace mode (`PACE`), electrical deployment (`ERS`), engine map (`ENGINE`: `Safe/Standard/Push`), starting fuel in kg (`FUEL`), and the **5 `SETUP` parameters** (`0–100`: front wing, rear wing, camber/stability, suspension/ride height, and differential/brakes).
- `IF ... THEN [ONCE] ...`: conditional rules evaluated lap by lap by the AST engine (`SAFETY_CAR`, `VSC`, `WEATHER`, `TYRE_WEAR`, `LAP`, `TOTAL_LAPS`, `TEAMMATE_BEHIND`, `GAP_BEHIND`, `PACE_DIFF`, etc.) triggering pit stops (`PIT`), pace/ERS/engine changes, or team orders (`TEAM_ORDER Swap / Hold`). `ONCE` ensures a rule fires at most once.

---

### 3. Free Practice (`FP1–FP3`) — Feedback from Both Race Engineers

When Free Practice is simulated, each driver runs with the `SETUP` defined in `*str.txt` and receives a diagnostic report from their Race Engineer so you can refine the setup before **Parc Fermé** locks in Qualifying:

```plaintext
[FP1–FP3 · Albert Park Circuit (Melbourne) · Lando Norris (MCL) · Ing. Will Joseph (Afinidad 80.4%)]
Mejor vuelta FP: 1:17.773 (46 vueltas) | Confianza de Setup: 98.8%
Radio: Will Joseph a NOR: «¡Clavado! 5/5 parámetros en verde, confianza del 99% lista para clasificación.»

  - Carga Alerón Delantero  [62] -> OPTIMAL | Ventana sugerida: 58–68 ("El coche responde perfecto.")
  - Carga Alerón Trasero    [64] -> OPTIMAL | Ventana sugerida: 60–70 ("El coche responde perfecto.")
  - Camber y Estabilidad    [58] -> OPTIMAL | Ventana sugerida: 56–66 ("El coche responde perfecto.")
  - Suspensión y Altura     [56] -> OPTIMAL | Ventana sugerida: 54–64 ("El coche responde perfecto.")
  - Diferencial y Frenos    [52] -> OPTIMAL | Ventana sugerida: 46–56 ("El coche responde perfecto.")
```

**How does this impact gameplay?**
- The higher the driver's `Fbk` rating, the engineer's `setup_feedback` rating, and their **Affinity**, the narrower and more accurate the suggested window (`58–68` versus much wider ranges under low affinity).
- After reading Free Practice feedback, the manager can tweak the 5 `SETUP` values in `*str.txt` (and re-run practice if league rules allow) before Qualifying to push **Setup Confidence** toward 100%, unlocking real tenths per lap in Qualifying and the Race.

---

### 4. Qualifying (`Q1 / Q2 / Q3`), Purple Sectors & Starting Grid (Real `.txt` Extract)

Once Qualifying is run, **Parc Fermé** locks and the official `.txt` report combines the starting grid with a **technical qualifying chronicle** highlighting Q1/Q2 knockouts, **purple sectors** citing real circuit corner names, and grid penalties:

```plaintext
================================================================================================
F1MS GRAND PRIX REPORT - BAHRAIN INTERNATIONAL CIRCUIT (SAKHIR) (BAHRAIN)
Vueltas: 57 | Longitud: 5.412 km | Clima: Seco | Crónica: EQUILIBRADA
================================================================================================

PARRILLA DE SALIDA (TRAS CLASIFICACIÓN Y SANCIONES)
------------------------------------------------------------------------------------------------
Grid Qual Piloto                Esc.   Mejor Vuelta  Comp.   Pen.
------------------------------------------------------------------------------------------------
P1   Q1   Lando Norris          MCL    1:28.823      Soft    -
P2   Q2   Lewis Hamilton        FER    1:28.924      Soft    -
P3   Q3   Charles Leclerc       FER    1:28.935      Soft    -
P4   Q4   Oscar Piastri         MCL    1:29.101      Soft    -
P5   Q5   Max Verstappen        RBR    1:29.118      Soft    -
P6   Q6   Yuki Tsunoda          RBR    1:29.240      Soft    -

CRÓNICA Y TELEMETRÍA DE CLASIFICACIÓN (Q1 / Q2 / Q3)
------------------------------------------------------------------------------------------------
  * [AMBIENTE] Semáforo verde para la lucha contra el crono en Bahrain International Circuit (Sakhir) (pista seca). Neumáticos Blandos montados desde el primer intento.
  * [Q1] Lando Norris (MCL) marca la referencia inicial con 1:29.393. Caen en el primer corte: Lance Stroll (AST), Oliver Bearman (HAA), Gabriel Bortoleto (SAU), Isack Hadjar (VCB), Pierre Gasly (ALP).
  * [Q2] Evolución notable de la pista: Oscar Piastri (MCL) lidera la Q2 en 1:29.164. Se quedan a las puertas de la Q3: Liam Lawson (VCB), Kimi Antonelli (MER), Esteban Ocon (HAA), Nico Hülkenberg (SAU), Franco Colapinto (ALP).
  * [TELEMETRÍA · S1 PÚRPURA] Charles Leclerc (FER) clava el mejor primer sector en la frenada de la curva 1 (Michael Schumacher) deteniendo el parcial en 27.290s.
  * [TELEMETRÍA · S2 PÚRPURA] Carlos Sainz (WIL) vuela en la bajada ciega de la curva 10 y se lleva el récord del segundo sector (30.466s).
  * [TELEMETRÍA · S3 PÚRPURA] Alex Albon (WIL) marca el mejor tercer parcial en la salida de la curva 14 hacia la recta principal con 27.583s.
  * [POLE POSITION] Lando Norris (MCL) conquista la Pole Position en Bahrain International Circuit (Sakhir) con 1:28.823; Lewis Hamilton (FER) completará la primera fila a +0.101s.
```

**Quick guide:**
- `Grid` is the actual starting slot after penalties (`Pen.`, e.g. `+10` for a 5th ICE unit), whereas `Qual` reflects pure `Q1 → Q2 → Q3` qualifying order.
- Each of the **64 circuits** includes real corner landmarks per sector (`S1/S2/S3`), automatically personalizing both Qualifying telemetry and live Race commentary.

---

### 5. Lap-by-Lap Live Commentary (`Balanced` / `Exhaustive`) & Final Classification

Before simulating the GP, the race director chooses between **Balanced** commentary (brisk live coverage focused on the Top 10, battles, key pit stops, weather, and high-tension moments) or **Exhaustive** commentary (the entire grid and every pit stop). Both modes guarantee **100% identical** physical race results for the same seed:

```plaintext
DIRECTO VUELTA A VUELTA — NARRACIÓN EN VIVO (EQUILIBRADA)
------------------------------------------------------------------------------------------------
V01 · S1 | ¡Se apagan los semáforos en Bahrain International Circuit (Sakhir) (pista seca)! Lando Norris (MCL) defiende la pole con firmeza al paso por la frenada de la curva 1 (Michael Schumacher) con Hamilton pegado a su alerón trasero.
V01 · S1 | ¡Nuevo líder en Bahrain International Circuit (Sakhir)! Lewis Hamilton (FER) apura la trayectoria en la frenada de la curva 1 (Michael Schumacher) y deja atrás a Lando Norris (MCL).
V03 · S3 | ¡Al frente de la carrera! Piastri (MCL) encuentra el hueco exacto sobre Hamilton (FER) en la salida de la curva 14 hacia la recta principal, con el DRS abierto, y se coloca P1.
V23 · S3 | ¡DRAMA EN EL PIT LANE! Parada desastrosa para Nico Hülkenberg (SAU): 6.73s detenido por pistola neumática reemplazada en rueda trasera izquierda al montar Duros.
V24 · S3 | ¡Parada relámpago de los mecánicos de McLaren Formula 1 Team! Lando Norris cambia de Medios a Duros en unos espectaculares 2.24s.
V28 · S1 | [ECUADOR DEL GP] Llegamos a mitad de carrera en Bahrain International Circuit (Sakhir): Oscar Piastri (MCL) lidera con Medios (37% desgaste) con +0.42s sobre Lewis Hamilton (FER).
V38 · S2 | ¡Defensa de manual de Oscar Piastri (MCL)! Cierra la puerta por el interior en la bajada ciega de la curva 10 y contiene el ataque de Hamilton (FER) por el liderato.
V40 · S3 | Telemetría en púrpura: Lewis Hamilton (FER) baja la referencia del GP a 1:30.632 con neumáticos Medios (1v) y desbanca el tiempo de TSU.
V52 · S1 | [RECTA FINAL · 5 VUELTAS] ¡Tensión máxima en Bahrain International Circuit (Sakhir)! Charles Leclerc (FER) acecha a Max Verstappen (RBR) a tan solo +0.19s por la victoria.
V57 · S1 | [ÚLTIMA VUELTA] ¡Giro definitivo en Bahrain International Circuit (Sakhir)! Solo +0.09s separan a Max Verstappen (RBR) y Charles Leclerc (FER) rumbo a la bandera a cuadros.
V57 · S3 | Vuelta rápida púrpura definitiva del GP para Lewis Hamilton (FER), que dejó el récord del día en 1:30.252.
V57 · S3 | ¡BANDERA A CUADROS DE PHOTO FINISH! Charles Leclerc (Scuderia Ferrari HP) cruza la meta tras la salida de la curva 14 hacia la recta principal y se lleva una victoria agónica en Bahrain International Circuit (Sakhir) por apenas +0.313s sobre Lando Norris (MCL).

CLASIFICACIÓN FINAL DEL GRAN PREMIO
------------------------------------------------------------------------------------------------
Pos  Grid  Piloto                Esc.  Vueltas Tiempo / Gap   VR         Pits Pts  Rat  Compuestos
------------------------------------------------------------------------------------------------
P1   P3    Lewis Hamilton        FER   57      88:09.014      1:30.227*  2    26   10.0 S->M
P2   P5    Max Verstappen        RBR   57      +0.341s        1:31.048   1    18   10.0 M->H
P3   P2    Oscar Piastri         MCL   57      +0.481s        1:30.292   2    15   9.6  S->M
P4   P4    Lando Norris          MCL   57      +0.570s        1:31.189   1    12   8.6  M->H
P5   P1    Charles Leclerc       FER   57      +0.706s        1:31.174   1    10   7.3  M->H
P6   P6    George Russell        MER   57      +11.369s       1:31.456   1    8    7.3  M->H
P7   P12   Yuki Tsunoda          RBR   57      +15.026s       1:30.742   2    6    9.4  S->M
P8   P8    Kimi Antonelli        MER   57      +22.148s       1:30.772   2    4    7.8  S->M
P9   P7    Fernando Alonso       AST   57      +27.522s       1:31.471   1    2    7.1  M->H
P10  P10   Carlos Sainz          WIL   57      +32.842s       1:31.752   1    1    8.0  M->H
```

**How to read the table:**
- `Tiempo / Gap` & `Vueltas`: the winner displays total race time; lapped drivers automatically display `+1 Vuelta` / `+N Vueltas` along with their actual laps completed.
- `VR` with an asterisk (`1:30.227*`): purple fastest lap of the race (+1 bonus point if finishing inside the Top 10 under active rules; hence Hamilton scores `25 + 1 = 26` pts).
- `Pits` & `Compuestos` (`S->M`, `M->H`): pit stops completed and dry compounds used (enforcing the FIA rule requiring at least 2 dry compounds in a dry race).
- `Rat` (`0.0–10.0`): automatic editorial rating based on finishing position, comeback (`Grid → Pos`), pace, and mistakes.

---

### 6. Editorial Chronicle & Anti-Fraud Certificate (`F1MS SECURITY SEAL`)

The bottom of the `.txt` file automatically generates a **varied, deterministic 6-section journalistic chronicle** (incorporating real circuit corners, overtake/defense/lapped-car counts, and qualifying purple sectors) alongside a **chained HMAC-SHA256 cryptographic seal** preventing re-rolls or tampering in online leagues:

```plaintext
================================================================================================
EL ANÁLISIS DEL CRONISTA (RESUMEN EDITORIAL)
------------------------------------------------------------------------------------------------
DUELO AL LÍMITE EN BAHRAIN INTERNATIONAL CIRCUIT (SAKHIR): LEWIS HAMILTON RESISTE A MAX VERSTAPPEN
Claves: Final apretado (0.34s) | VR: HAM | DotD: HAM
------------------------------------------------------------------------------------------------
[VEREDICTO Y PULSO GENERAL]
Triunfo de enorme autoridad para Lewis Hamilton (Scuderia Ferrari HP), seguido por Max Verstappen (+0.341s)
y Oscar Piastri (+0.481s) sobre las 57 vueltas de Bahrain International Circuit (Sakhir) en condiciones de pista seco.
...
[ESTRATEGIA DEL MURO Y PARADAS EN BOXES]
El ganador completó 2 parada(s) empleando los compuestos Soft → Medium. El pit lane dejó momentos críticos
con 1 parada(s) lenta(s), destacando la incidencia de ALO (7.73s por salida retenida por tráfico en el pit lane).

[NOMBRES PROPIOS Y PILOTO DEL DÍA]
El reconocimiento de Piloto del Día recae en HAM. Mención especial también para Yuki Tsunoda (RBR), mayor
remontada de la jornada tras escalar +5 posiciones desde P12 hasta P7.

================================================================================================
CERTIFICADO DE INTEGRIDAD Y UNICIDAD ANTIFRAUDE (F1MS SECURITY SEAL)
------------------------------------------------------------------------------------------------
Piloto del Día (DotD)           : HAM
Vuelta Rápida (Púrpura)         : HAM (1:30.227)
Semilla determinista F1MS       : 202601
Sello Criptografico de Unicidad : F1MS-SEAL-D3F3-CFA5-CA16-B073
Eslabon de Cadena en Campeonato : GENESIS-0000-0000-0000
Huella Pre-GP (Coches/Estrat.)  : SHA256-7d817944fd7cc76d809f0e38
Huella de Resultados y Cronica  : SHA256-a16a5c6abbbc55bcb25f995c
Verificacion Antifraude         : CERTIFICADO VERIFICADO - SIMULACION UNICA
================================================================================================
```

**Why does this certificate matter in a league?**
- Each Grand Prix can be simulated **only once** (any re-simulation attempt returns `HTTP 409` and is logged in `blocked_resim_attempts`).
- Every seal chains the previous GP's `Eslabon de Cadena` with the `Huella Pre-GP` (cars and strategies) and `Huella de Resultados`. Any league member can paste the published `.txt` report into the **Race Center** auditor (`/api/grand-prix/{gp_id}/verify-txt` and `/verify-integrity`) to verify bit-for-bit that the file was neither edited nor re-simulated.

---

## ⚡ Architecture, Performance & Production Operations

- **Optimized queries with `defer()` & on-demand loading**: championship listings (`/overview`, `/rollover`), audits, and strategy pages omit heavy blobs (`snapshots_json`, `txt_report`, `events_json`); `GET /api/grand-prix/{gp_id}?include_snapshots=false` lets the Pit Wall skip lap-by-lap telemetry downloads.
- **HTTP compression & caching**: `GZipMiddleware` (FastAPI) and `gzip on` (Nginx) compress JSON/text/SVG responses >1 kB; `GET /api/circuits` sets `Cache-Control: public, max-age=3600`.
- **Non-blocking event loop & hardened SQLite**: the physics engine and `.txt` rendering run in worker threads via `asyncio.to_thread(...)`, and SQLite connections automatically enforce `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `synchronous=NORMAL`, and `busy_timeout=5000`.
- **Observability & real healthcheck**: `GET /api/health` checks live database connectivity (`SELECT 1`, returning `503` if degraded) and a pure ASGI middleware attaches `X-Process-Time` while logging slow requests (`>= 500 ms`).
- **Lightweight, resilient Web Portal**: lazy-loaded (`React.lazy` + `Suspense`) secondary views, URL-synchronized state (`?tab=...&champ=...&gp=...`), recovery `ErrorBoundary`, and accessible live alerts (`aria-live`).
- **Multi-worker ready authentication**: token revocation (`jti`) and `/api/auth/login` rate-limiting are shared via **Redis** across API replicas with automatic backoff and transparent in-memory fallback in local dev/test environments.

---

## 🚀 Quick Local Start (1-Click on Windows)

1. Install **Python 3.11+** and **Node.js 20 LTS+**.
2. Run **`start-local.bat`** (or `.\start-local.ps1` in PowerShell):

```powershell
.\start-local.ps1
```

Optional parameters:
```powershell
.\start-local.ps1 -SeedDemo       # Automatically seeds a demo F1 2025 season
.\start-local.ps1 -ForceRestart   # Restarts existing processes on ports 8000 / 5173
.\start-local.ps1 -NoBrowser      # Does not open the browser automatically
```

---

## 🛠️ Docker Environment (PostgreSQL 16 + Redis 7 + ARQ Worker + Full Stack)

```bash
cp .env.example .env
# Option A: Infrastructure only (Postgres + Redis) for local development
docker compose up -d
uv sync --dev

# Apply Alembic migrations
uv run --directory apps/api alembic upgrade head

# Terminal 1: FastAPI API
uv run uvicorn f1ms_api.main:app --reload --port 8000

# Terminal 2: ARQ Worker (for /api/grand-prix/{gp_id}/simulate-race-async)
uv run arq f1ms_worker.tasks.WorkerSettings

# Terminal 3: Broadcast F1 React Frontend
cd apps/web && npm install && npm run dev

# Option B: Full containerized stack (Postgres + Redis + API + Worker + Nginx Web on :8080)
docker compose --profile full up -d --build
```

---

## 🧪 Testing & Code Quality

```bash
# Python lint (Ruff)
uv run ruff check packages apps

# Verify Alembic migrations on a fresh SQLite database
uv run --directory apps/api alembic upgrade head

# Python tests — 36 tests (F1 engine, 64 circuits/importers, E2E API, Redis Auth & ARQ worker)
APP_ENV=test uv run pytest -v

# Frontend tests — 12 tests (Vitest + Testing Library)
npm --prefix apps/web test

# Production build with code-splitting (TypeScript + Vite)
npm --prefix apps/web run build
```

---

## 📃 License

This project is distributed under the [MIT](LICENSE) license.

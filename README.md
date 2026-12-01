# 🏎️ F1MS Modern – Simulador de Fórmula 1 y Portal de Campeonato

<p>
  <a href="./README.en.md"><img src="https://flagcdn.com/24x18/gb.png" alt="EN" width="24" height="18" /> <img src="https://img.shields.io/badge/English-0e75b6?style=flat-square" alt="English" /></a>
  &nbsp;&nbsp;
  <a href="./README.fr.md"><img src="https://flagcdn.com/24x18/fr.png" alt="FR" width="24" height="18" /> <img src="https://img.shields.io/badge/Fran%C3%A7ais-0e75b6?style=flat-square" alt="Français" /></a>
</p>

![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white&style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688?logo=fastapi&logoColor=white&style=flat-square)
![React](https://img.shields.io/badge/React%20%2B%20TypeScript-Vite-61DAFB?logo=react&logoColor=0b1320&style=flat-square)
![Database](https://img.shields.io/badge/DB-SQLite%20%7C%20PostgreSQL%2016-336791?logo=postgresql&logoColor=white&style=flat-square)
![Integrity](https://img.shields.io/badge/Antifraude-HMAC--SHA256-f59e0b?style=flat-square)
![Visitas](https://komarev.com/ghpvc/?username=ddomene&label=Visitas&color=0e75b6&style=flat-square)

**F1MS Modern** es una plataforma completa de gestión integral de escuderías de Fórmula 1 y simulación determinista de Grandes Premios. Inspirada en la arquitectura de **ESMS Modern**, combina un **motor determinista puro en Python**, una **API REST/WebSocket con FastAPI** y un **portal web Broadcast F1 Telemetry en React + TypeScript** (con favicon vectorial `favicon.svg` + `favicon.ico` + `apple-touch-icon.png`), manteniendo compatibilidad de importación/exportación mediante archivos `.txt` y hojas de estrategia `*str.txt`.

---

## 📸 Capturas del Portal Web

### 🏆 Mundial (WDC / WCC) y Clasificaciones
![Mundial F1 2026 — WDC y WCC](docs/screenshots/01-championship-dashboard.png)

### 📺 Race Center 2D (Mapa SVG en vivo, Timing Tower TV y Sello HMAC-SHA256)
![Race Center 2D — Telemetría y Timing Tower](docs/screenshots/02-race-center-2d.png)

### 🎛️ Muro de Boxes (`*str.txt`, Setup de 5 parámetros y Feedback de Ingenieros)
![Muro de Boxes — Setup y Feedback FP1–FP3](docs/screenshots/03-pit-wall-strategy.png)

### 🏭 Fábrica & I+D (6 piezas de coche, Unidad de Potencia por asiento, Cost Cap y ATR/CFD)
![Fábrica & I+D — Monoplaza y Unidad de Potencia](docs/screenshots/04-factory-rd.png)

### 👥 Escudería, Cuerpo Técnico (7 Roles) y Equipo de Boxes
![Escudería, Staff y Entrenamiento del Equipo de Boxes](docs/screenshots/05-team-staff-pitcrew.png)

### 🌍 Admin · Catálogo Real de 64 Circuitos (F1 2000–2026 + FIA Grado 1 + 14 Óvalos EE. UU. / Canadá)
![Admin — Catálogo Real de 64 Circuitos y Óvalos Norteamérica](docs/screenshots/06-admin-circuits-catalog.png)

---

## 🧩 Módulos Incluidos

| Módulo | Descripción |
| :--- | :--- |
| 🏆 **Mundial (WDC / WCC)** | Mundial de Pilotos y Constructores simultáneos, calendario Estándar/Sprint, selector de densidad narrativa (`Equilibrada` / `Exhaustiva`) y ejecución flexible **Síncrona** o en **2.º Plano (Worker ARQ)** con polling en directo |
| 📺 **Race Center 2D** | **Mapa 2D SVG con curvas suaves Catmull-Rom, sectores `S1/S2/S3` y nombres de curvas reales**, replay WebSocket (`1x/2x/5x/Instant`), **gráfica SVG interactiva de evolución de posiciones (`P1–P20`)**, **filtros de eventos** (`Todos`, `Adelantamientos`, `Boxes`, `Incidentes / SC`, `Telemetría / VR`), Timing Tower TV, Stints, doblados (`+N Vueltas`), Crónica Editorial variada (6 secciones), reporte `.txt` y **Sello SHA-256** |
| 🎛️ **Muro de Boxes (`*str.txt`)** | Setup de 5 parámetros con feedback en vivo de los **2 Ingenieros de Carrera** en Libres (`0–100%`), constructor visual **AST** (`ONCE`, `AND`, `OR`, `NOT`), editor `*str.txt`, carga ligera sin snapshots (`?include_snapshots=false`) y secreto pre-sesión |
| 🏭 **Fábrica & I+D (UP)** | Diseño, Fabricación e Investigación de **6 piezas de coche** y **4 componentes de Unidad de Potencia**, **entregas por plazos reales (`gps_required`) con tabla de *Mejoras en Camino***, desgaste dinámico de UP por asiento (`vueltas × modo motor`), **Fabricantes vs. Clientes**, **Cost Cap FIA**, horas **ATR/CFD** y cupos con sanciones en parrilla |
| 👥 **Escudería, Staff & Boxes** | 2 pilotos titulares + reserva, **7 roles de cuerpo técnico completo**, afinidad Piloto–Ingeniero, entrenamiento interactivo del **Equipo de Boxes** y exportación `.txt` |
| 🔎 **Perfilado & Finanzas** | **Equipo de Perfilado (Scouting)** para ojear y fichar pilotos (`F2`/`F3`/libres) y personal técnico, más tesorería y contratos de patrocinadores |
| 🌍 **Admin · Temporada y Circuitos** | Catálogo real de **64 circuitos** (`F1 2000–2026` + trazados **FIA Grado 1** + **14 Óvalos EE. UU./Canadá** con Indy 500) con trazados 2D SVG y curvas por sector, importador **Jolpica-F1** (`1950–actualidad`) + presets offline (`2026`, `2025`, `2005`, `1998`), presets de Eras históricas, validador global con **Auto-Fix** y **Salto de Temporada (`Rerater` + Cambio de Reglamento)** |
| 🔐 **Setup Inicial y Seguridad Auth** | Alta única del primer `ADMIN` en `/setup-admin` con bloqueo permanente **HTTP 404**, rotación de refresh tokens, revocación `jti` y rate-limit de login sincronizados en **Redis** (con fallback automático a memoria) |

---

## 🏁 Catálogo Completo de Circuitos (64 Trazados 2D)

Todos los circuitos incluyen perfil físico completo (pesos aerodinámicos alta/media/baja velocidad, potencia, abrasión, dificultad de adelantamiento, probabilidad de lluvia/SC, zonas DRS, setup ideal), sus **3 referencias de curvas reales por sector (`S1/S2/S3`)** y geometría 2D SVG suavizada para el Race Center.

| Categoría | Código | Total | Descripción |
| :--- | :--- | :---: | :--- |
| 🟢 **Calendario F1 2025–2026** | `F1_CURRENT` | **24** | Todos los trazados del calendario actual, incluido **Madring (Madrid – IFEMA 2026+)** |
| 🔵 **Históricos F1 2000–2025** | `F1_2000_2025` | **16** | Circuitos que acogieron Grandes Premios entre 2000 y 2025 (Imola, Sepang, Hockenheim, Estambul, Fuji, Sakhir Outer, etc.) |
| 🟡 **FIA Grado 1 sin GP (2000–2026)** | `GRADE_1_NON_F1` | **10** | Trazados con licencia FIA Grado 1 aptos para F1 sin carrera oficial en 2000–2026 (MotorLand Aragón, Jerez, Estoril, Fiorano, Buriram, etc.) |
| 🟣 **Óvalos EE. UU. / Canadá** | `OVAL_NA` | **14** | **Indianápolis Oval (Indy 500 · F1 1950–1960)** + 10 óvalos estadounidenses y 3 óvalos asfaltados canadienses (con física de rebufo y sin DRS) |

### 🟢 Calendario F1 2025–2026 (24 circuitos · `F1_CURRENT`)

| # | Slug | Circuito | País | Vueltas | Longitud | DRS | Años F1 |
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

### 🔵 Históricos F1 2000–2025 (16 circuitos · `F1_2000_2025`)

| # | Slug | Circuito | País | Vueltas | Longitud | DRS | Años F1 |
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
| 40 | `sakhir-outer` | Bahrain International Circuit — Outer (Sakhir) | Bahrain | 87 | 3.543 km | 3 | 2020 (GP Sakhir) |

### 🟡 FIA Grado 1 sin GP oficial en 2000–2026 (10 circuitos · `GRADE_1_NON_F1`)

| # | Slug | Circuito | País | Vueltas | Longitud | DRS | Notas / Licencia |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 41 | `motorland-aragon` | MotorLand Aragón (Alcañiz) | Spain | 58 | 5.345 km | 2 | Sin GP oficial (FIA Grade 1) |
| 42 | `buriram` | Chang International Circuit (Buriram) | Thailand | 67 | 4.554 km | 3 | Sin GP oficial (FIA Grade 1) |
| 43 | `kuwait` | Kuwait Motor Town | Kuwait | 55 | 5.609 km | 2 | Sin GP oficial (FIA Grade 1) |
| 44 | `dubai` | Dubai Autodrome (GP Circuit) | UAE | 57 | 5.390 km | 2 | Sin GP oficial (FIA Grade 1) |
| 45 | `igora-drive` | Igora Drive (Saint Petersburg) | Russia | 59 | 5.183 km | 2 | Sin GP oficial (FIA Grade 1) |
| 46 | `moscow-raceway` | Moscow Raceway | Russia | 77 | 3.955 km | 2 | Sin GP oficial (FIA Grade 1) |
| 47 | `hanoi` | Hanoi Street Circuit | Vietnam | 55 | 5.613 km | 3 | Sin GP oficial (Cancelado 2020 · Grade 1) |
| 48 | `fiorano` | Pista di Fiorano (Maranello) | Italy | 102 | 2.997 km | 1 | Sin GP oficial (Pista Test FIA Grade 1) |
| 49 | `jerez` | Circuito de Jerez – Ángel Nieto | Spain | 69 | 4.428 km | 2 | 1986–1997 (FIA Grade 1 · Sin GP 2000–2026) |
| 50 | `estoril` | Autódromo do Estoril | Portugal | 73 | 4.182 km | 2 | 1984–1996 (FIA Grade 1 · Sin GP 2000–2026) |

### 🟣 Óvalos de EE. UU. y Canadá (14 circuitos · `OVAL_NA`)

| # | Slug | Circuito | País | Vueltas | Longitud | DRS | Tipo / Historia |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 51 | `indianapolis-oval` | Indianapolis Motor Speedway (Oval · Indy 500) | USA | 200 | 4.023 km | 0 | 1950–1960 (Indy 500 · Mundial F1) |
| 52 | `daytona-oval` | Daytona International Speedway (Tri-Oval) | USA | 120 | 4.023 km | 0 | Tri-oval 2.5 mi (31° peralte) |
| 53 | `talladega` | Talladega Superspeedway | USA | 115 | 4.281 km | 0 | Tri-oval 2.66 mi (33° peralte) |
| 54 | `pocono` | Pocono Raceway (Tricky Triangle) | USA | 125 | 4.023 km | 0 | Triángulo 2.5 mi (IndyCar/NASCAR) |
| 55 | `michigan` | Michigan International Speedway | USA | 125 | 3.219 km | 0 | D-oval 2.0 mi (18° peralte) |
| 56 | `texas-oval` | Texas Motor Speedway (Fort Worth) | USA | 150 | 2.414 km | 0 | Quad-oval 1.5 mi (IndyCar/NASCAR) |
| 57 | `homestead` | Homestead-Miami Speedway | USA | 150 | 2.414 km | 0 | 1.5 mi progresivo (IndyCar/NASCAR) |
| 58 | `gateway` | World Wide Technology Raceway (Gateway) | USA | 160 | 2.012 km | 0 | 1.25 mi asimétrico (IndyCar) |
| 59 | `milwaukee` | Milwaukee Mile | USA | 190 | 1.633 km | 0 | Milla plana clásica (1903 · IndyCar) |
| 60 | `phoenix-oval` | Phoenix Raceway (Avondale Oval) | USA | 190 | 1.609 km | 0 | 1.0 mi con *dogleg* (IndyCar/NASCAR) |
| 61 | `iowa` | Iowa Speedway (Newton) | USA | 210 | 1.439 km | 0 | Short track 0.875 mi (IndyCar) |
| 62 | `sanair` | Sanair Super Speedway (Saint-Pie) | Canada | 200 | 1.329 km | 0 | Tri-oval Quebec · CART IndyCar 1984–1986 |
| 63 | `jukasa` | Jukasa Motor Speedway (Cayuga) | Canada | 200 | 1.006 km | 0 | Short track Ontario · 0.625 mi (15° peralte) |
| 64 | `delaware-speedway` | Delaware Speedway (Ontario) | Canada | 200 | 0.805 km | 0 | Media milla asfaltada Ontario (1952) |

---

## 👥 Estructura Completa de Escudería (7 Roles Especializados)

- **2 Pilotos Titulares (+ Reserva)**: 9 atributos (`Qua`, `Pac`, `Ovt`, `Def`, `Tyr`, `Wet`, `Str`, `Con`, `Fbk`), edad, potencial, moral y contrato.
- **Jefe Técnico**: responsable del desarrollo técnico global y del diseño mecánico (**Chasis** y **Suspensión**).
- **Jefe de Aerodinámica**: responsable del diseño aerodinámico y control de calidad (**Alerón Delantero**, **Alerón Trasero**, **Fondo Plano** y **Pontones**).
- **Director Deportivo**: operaciones desde pista y dirección/entrenamiento del **Equipo de Boxes** (`Velocidad`, `Seguridad`, `Equilibrado`, `Recuperación`).
- **2 Ingenieros de Carrera** *(1 por piloto)*: generan el feedback de los 5 parámetros de Setup durante Libres (`FP1–FP3`) y coordinan carrera y boxes con afinidad progresiva Piloto–Ingeniero.
- **Equipo de Ingeniería**: diseña, fabrica e investiga piezas gestionando horas **ATR (Túnel de Viento)**, **CFD** y **Cost Cap FIA**.
- **Equipo de Perfilado (Scouting)**: ojea pilotos y personal técnico revelando atributos reales y habilitando fichajes.
- **Equipo de Boxes (Pit Crew)**: entrenable entre GPs equilibrando tiempo base de parada, tasa de error y fatiga acumulada.

---

## 📄 Así se juega: Extractos Reales de los Archivos `.txt` (Flujo Completo de un GP)

El corazón de **F1MS Modern** (heredero directo del ecosistema clásico **ESMS**) gira en torno a archivos `.txt` legibles, editables y verificables criptográficamente. Todo puede hacerse desde el portal web o importando/exportando los `.txt` directamente.

### 1. Plantilla de Escudería (`mcl.txt`) — Coche, UP, Staff y Pilotos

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

**¿Qué significa cada bloque?**
- `PU ... | WORKS NO`: indica si la escudería es **Fabricante** (`WORKS YES`, puede diseñar ICE/Turbo/ERS/Caja) o **Cliente** (`WORKS NO`, solo desarrolla mapas ERS, refrigeración y fiabilidad).
- `CAR FW RW FLR SPD CHS SUS`: rendimiento (`20–100`) de las **6 piezas del monoplaza** (Alerón Delantero, Alerón Trasero, Fondo Plano, Pontones, Chasis y Suspensión).
- `STAFF` y `PIT_CREW`: los 7 roles del equipo técnico, afinidad de los 2 Ingenieros de Carrera (`AFF`) y estado del equipo de boxes (tiempo base, tasa de error y fatiga).
- `C1 / C2 / RES`: los 2 pilotos titulares + reserva con sus **9 atributos** (`Qua` clasificación, `Pac` ritmo, `Ovt` adelantamiento, `Def` defensa, `Tyr` gestión de gomas, `Wet` lluvia, `Str` salida, `Con` consistencia, `Fbk` feedback técnico).

---

### 2. Hoja de Estrategia y Setup (`mclstr.txt` · Lenguaje AST)

Antes de cada sesión, cada Team Principal envía su estrategia con **secreto pre-sesión** (invisible para rivales hasta que finaliza el GP):

```plaintext
TEAM MCL
CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 62,64,58,56,52
CAR 2 PIA | START_TYRE Soft   | PACE Push     | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,62,56,56,54

IF (SAFETY_CAR == TRUE OR VSC == TRUE) AND LAP >= 14 AND TYRE_WEAR >= 35 THEN ONCE PIT CAR 1 Hard
IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 1 Inter
IF TYRE_WEAR >= 72 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 2 Hard
IF TEAMMATE_BEHIND == TRUE AND GAP_BEHIND <= 0.8 AND PACE_DIFF >= 0.4 THEN ONCE TEAM_ORDER Swap
```

**¿Qué controla cada línea?**
- `CAR 1 / CAR 2`: compuesto de salida (`Soft/Medium/Hard/Inter/Wet`), modo inicial de ritmo (`PACE`), despliegue eléctrico (`ERS`), mapa de motor (`ENGINE`: `Safe/Standard/Push`), combustible en kg (`FUEL`) y los **5 parámetros de `SETUP`** (`0–100`: alerón delantero, alerón trasero, camber/estabilidad, suspensión/altura y diferencial/frenos).
- `IF ... THEN [ONCE] ...`: reglas condicionales evaluadas vuelta a vuelta por el motor AST (`SAFETY_CAR`, `VSC`, `WEATHER`, `TYRE_WEAR`, `LAP`, `TOTAL_LAPS`, `TEAMMATE_BEHIND`, `GAP_BEHIND`, `PACE_DIFF`, etc.) que ejecutan paradas (`PIT`), cambios de ritmo/ERS/motor u órdenes de equipo (`TEAM_ORDER Swap / Hold`). `ONCE` garantiza que la orden se dispare una sola vez.

---

### 3. Entrenamientos Libres (`FP1–FP3`) — Feedback de los 2 Ingenieros de Carrera

Al simular Libres, cada piloto rueda con el `SETUP` de su `*str.txt` y recibe un diagnóstico de su Ingeniero de Carrera para ajustar los reglajes antes de que se cierre el **Parque Cerrado** en Clasificación:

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

**¿Cómo influye en el juego?**
- Cuanto mayores son el atributo `Fbk` del piloto, el `setup_feedback` del ingeniero y su **Afinidad**, más estrecha y precisa es la ventana sugerida (`58–68` frente a rangos mucho más amplios con baja afinidad).
- Tras leer el feedback de Libres, el mánager puede ajustar los 5 números de `SETUP` en `*str.txt` (y re-simular Libres si la liga lo permite) antes de Clasificación para subir su **Confianza de Setup** hacia el 100%, lo que da décimas reales por vuelta en Qualy y Carrera.

---

### 4. Clasificación (`Q1 / Q2 / Q3`), Sectores Púrpura y Parrilla (Extracto Real `.txt`)

Una vez disputada la Clasificación se bloquea el **Parque Cerrado** y el reporte oficial `.txt` combina la parrilla oficial con una **crónica técnica de clasificación** detallando cortes de Q1/Q2, **sectores púrpura** con los nombres reales de las curvas del circuito y sanciones de parrilla:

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

**Lectura rápida:**
- `Grid` es la posición real de salida tras aplicar penalizaciones (`Pen.`, p. ej. `+10` por 5.º motor ICE), mientras `Qual` refleja la posición pura en `Q1 → Q2 → Q3`.
- Cada uno de los **64 circuitos** incluye sus curvas reales por sector (`S1/S2/S3`), personalizando automáticamente tanto la telemetría de Clasificación como la narración de Carrera.

---

### 5. Directo Vuelta a Vuelta (`Equilibrada` / `Exhaustiva`) y Clasificación Final

Antes de simular el GP, el director de carrera elige entre narrativa **Equilibrada** (directo ágil centrado en el Top 10, duelos, paradas clave, clima y momentos de tensión) o **Exhaustiva** (toda la parrilla y todas las paradas). Ambos modos garantizan resultados físicos **100% idénticos** para una misma semilla:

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

**¿Cómo se lee la tabla?**
- `Tiempo / Gap` y `Vueltas`: el ganador muestra el tiempo total; los doblados muestran automáticamente `+1 Vuelta` / `+N Vueltas` y sus vueltas reales completadas.
- `VR` con asterisco (`1:30.227*`): vuelta rápida púrpura de la carrera (+1 punto extra si termina en el Top 10 bajo el reglamento activo; por eso Hamilton suma `25 + 1 = 26` pts).
- `Pits` y `Compuestos` (`S->M`, `M->H`): paradas ejecutadas y compuestos secos empleados (verificando la regla FIA de al menos 2 compuestos de seco en carrera seca).
- `Rat` (`0.0–10.0`): nota editorial automática según resultado, remontada (`Grid → Pos`), ritmo y errores.

---

### 6. Crónica Editorial y Certificado Antifraude (`F1MS SECURITY SEAL`)

El final del archivo `.txt` genera automáticamente una **crónica periodística variada y determinista en 6 bloques** (integrando las curvas reales del circuito, conteo de adelantamientos/defensas/doblados y registros púrpura de clasificación) junto al **sello criptográfico encadenado HMAC-SHA256** que impide repetir o alterar simulaciones en ligas online:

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

**¿Por qué importa este certificado en una liga?**
- Cada GP solo se puede simular **una única vez** (cualquier intento de re-simulación devuelve `HTTP 409` y queda contabilizado en `blocked_resim_attempts`).
- Cada sello encadena el `Eslabon de Cadena` del GP anterior con la `Huella Pre-GP` (coches y estrategias) y la `Huella de Resultados`. Cualquier participante puede pegar el `.txt` publicado en la liga en el auditor del **Race Center** (`/api/grand-prix/{gp_id}/verify-txt` y `/verify-integrity`) para confirmar bit a bit que el archivo no fue editado ni re-simulado.

---

## ⚡ Arquitectura, Rendimiento y Operación en Producción

- **Consultas optimizadas con `defer()` y carga bajo demanda**: los listados de campeonato (`/overview`, `/rollover`), auditorías y estrategias omiten blobs pesados (`snapshots_json`, `txt_report`, `events_json`); `GET /api/grand-prix/{gp_id}?include_snapshots=false` permite al Muro de Boxes evitar la descarga de telemetría vuelta a vuelta.
- **Compresión y caché HTTP**: `GZipMiddleware` (FastAPI) y `gzip on` (Nginx) comprimen respuestas JSON/texto/SVG >1 kB; `GET /api/circuits` publica `Cache-Control: public, max-age=3600`.
- **Event loop libre y SQLite endurecido**: el motor físico y el renderizado `.txt` se ejecutan en hilos vía `asyncio.to_thread(...)`, y las conexiones SQLite aplican automáticamente `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `synchronous=NORMAL` y `busy_timeout=5000`.
- **Observabilidad y healthcheck real**: `GET /api/health` valida conectividad a base de datos (`SELECT 1`, respondiendo `503` si está degradada) y el middleware ASGI puro añade `X-Process-Time` con registro de peticiones lentas (`>= 500 ms`).
- **Portal Web ligero y resiliente**: carga diferida (`React.lazy` + `Suspense`) de las 6 vistas secundarias, estado sincronizado en URL (`?tab=...&champ=...&gp=...`), `ErrorBoundary` de recuperación y alertas accesibles (`aria-live`).
- **Autenticación preparada para múltiples workers**: la revocación de tokens (`jti`) y el rate-limiting de `/api/auth/login` se comparten vía **Redis** entre réplicas API con backoff automático y fallback transparente a memoria en desarrollo/tests.

---

## 🚀 Arranque Rápido en Local (1-Clic en Windows)

1. Instala **Python 3.11+** y **Node.js 20 LTS+**.
2. Ejecuta **`start-local.bat`** (o `.\start-local.ps1` en PowerShell):

```powershell
.\start-local.ps1
```

Parámetros opcionales:
```powershell
.\start-local.ps1 -SeedDemo       # Siembra automáticamente una temporada F1 2025 de demostración
.\start-local.ps1 -ForceRestart   # Reinicia procesos previos en los puertos 8000 / 5173
.\start-local.ps1 -NoBrowser      # No abre el navegador automáticamente
```

---

## 🛠️ Entorno Docker (PostgreSQL 16 + Redis 7 + Worker ARQ + Stack Completo)

```bash
cp .env.example .env
# Opción A: Solo infraestructura (Postgres + Redis) para desarrollo local
docker compose up -d
uv sync --dev

# Aplicar migraciones Alembic
uv run --directory apps/api alembic upgrade head

# Terminal 1: API FastAPI
uv run uvicorn f1ms_api.main:app --reload --port 8000

# Terminal 2: Worker ARQ (para /api/grand-prix/{gp_id}/simulate-race-async)
uv run arq f1ms_worker.tasks.WorkerSettings

# Terminal 3: Frontend React Broadcast F1
cd apps/web && npm install && npm run dev

# Opción B: Stack completo en contenedores (Postgres + Redis + API + Worker + Web Nginx en :8080)
docker compose --profile full up -d --build
```

---

## 🧪 Pruebas y Calidad de Código

```bash
# Lint Python (Ruff)
uv run ruff check packages apps

# Verificación de migraciones Alembic sobre SQLite limpio
uv run --directory apps/api alembic upgrade head

# Tests Python — 36 pruebas (motor F1, 64 circuitos/importadores, API E2E, Redis Auth y worker ARQ)
APP_ENV=test uv run pytest -v

# Tests Frontend — 12 pruebas (Vitest + Testing Library)
npm --prefix apps/web test

# Build de producción con code-splitting (TypeScript + Vite)
npm --prefix apps/web run build
```

---

## 📃 Licencia

Este proyecto se distribuye bajo la licencia [MIT](LICENSE).

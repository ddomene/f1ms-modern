# 🏎️ F1MS Modern – Simulateur de Formule 1 et Portail de Championnat

<p>
  <a href="./README.md"><img src="https://flagcdn.com/24x18/es.png" alt="ES" width="24" height="18" /> <img src="https://img.shields.io/badge/Espa%C3%B1ol-0e75b6?style=flat-square" alt="Español" /></a>
  &nbsp;&nbsp;
  <a href="./README.en.md"><img src="https://flagcdn.com/24x18/gb.png" alt="EN" width="24" height="18" /> <img src="https://img.shields.io/badge/English-0e75b6?style=flat-square" alt="English" /></a>
</p>

![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white&style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688?logo=fastapi&logoColor=white&style=flat-square)
![React](https://img.shields.io/badge/React%20%2B%20TypeScript-Vite-61DAFB?logo=react&logoColor=0b1320&style=flat-square)
![Database](https://img.shields.io/badge/DB-SQLite%20%7C%20PostgreSQL%2016-336791?logo=postgresql&logoColor=white&style=flat-square)
![Integrity](https://img.shields.io/badge/Antifraude-HMAC--SHA256-f59e0b?style=flat-square)
![Visites](https://komarev.com/ghpvc/?username=ddomene&label=Visites&color=0e75b6&style=flat-square)

> 🌐 Ceci est la traduction française. Les captures d'écran de l'application et les extraits `.txt` de Grand Prix montrent l'interface et les textes générés en espagnol ; l'ensemble de la documentation et des explications est traduit.

**F1MS Modern** est une plateforme complète de gestion intégrale d'écuries de Formule 1 et de simulation déterministe de Grands Prix. Inspirée de l'architecture d'**ESMS Modern**, elle combine un **moteur déterministe pur en Python**, une **API REST/WebSocket asynchrone avec FastAPI** et un **portail web Broadcast F1 Telemetry en React + TypeScript** (avec favicon vectoriel `favicon.svg` + `favicon.ico` + `apple-touch-icon.png`), tout en conservant une compatibilité d'import/export par fichiers `.txt` et feuilles de stratégie `*str.txt`.

---

## 📸 Captures du Portail Web

### 🏆 Championnat du Monde (WDC / WCC) et Classements
![Championnat F1 2026 — WDC et WCC](docs/screenshots/01-championship-dashboard.png)

### 📺 Race Center 2D (Carte SVG en direct, Timing Tower TV et Sceau HMAC-SHA256)
![Race Center 2D — Télémétrie et Timing Tower](docs/screenshots/02-race-center-2d.png)

### 🎛️ Muret des Stands (`*str.txt`, Setup à 5 paramètres et Retour des Ingénieurs)
![Muret des Stands — Setup et Retours EL1–EL3](docs/screenshots/03-pit-wall-strategy.png)

### 🏭 Usine & R&D (6 pièces de monoplace, Unité de Puissance par baquet, Cost Cap et ATR/CFD)
![Usine & R&D — Monoplace et Unité de Puissance](docs/screenshots/04-factory-rd.png)

### 👥 Écurie, Staff Technique (7 Rôles) et Équipe des Stands
![Écurie, Staff et Entraînement de l'Équipe des Stands](docs/screenshots/05-team-staff-pitcrew.png)

### 🌍 Admin · Catalogue Réel de 64 Circuits (F1 2000–2026 + FIA Grade 1 + 14 Ovales États-Unis / Canada)
![Admin — Catalogue Réel de 64 Circuits et Ovales Amérique du Nord](docs/screenshots/06-admin-circuits-catalog.png)

---

## 🧩 Modules Inclus

| Module | Description |
| :--- | :--- |
| 🏆 **Championnat (WDC / WCC)** | Championnats Pilotes et Constructeurs simultanés, calendrier Standard/Sprint, sélecteur de densité narrative (`Équilibrée` / `Exhaustive`) et exécution flexible **Synchrone** ou en **Arrière-plan (Worker ARQ)** avec suivi en direct |
| 📺 **Race Center 2D** | **Carte 2D SVG avec courbes lisses Catmull-Rom, secteurs `S1/S2/S3` et noms réels des virages**, replay WebSocket (`1x/2x/5x/Instant`), **graphique SVG interactif d'évolution des positions (`P1–P20`)**, **filtres d'événements** (`Tous`, `Dépassements`, `Stands`, `Incidents / SC`, `Télémétrie / MT`), Timing Tower TV, Relais, retardataires (`+N Tours`), Chronique Éditoriale variée (6 sections), rapport `.txt` et **Sceau SHA-256** |
| 🎛️ **Muret des Stands (`*str.txt`)** | Setup à 5 paramètres avec retour en direct des **2 Ingénieurs de Course** en Essais Libres (`0–100 %`), constructeur visuel **AST** (`ONCE`, `AND`, `OR`, `NOT`), éditeur `*str.txt`, chargement allégé sans snapshots (`?include_snapshots=false`) et confidentialité pré-séance |
| 🏭 **Usine & R&D (UP)** | Conception, Fabrication et Recherche de **6 pièces de monoplace** et **4 composants d'Unité de Puissance**, **livraisons à délais réels (`gps_required`) avec tableau des *Améliorations en cours***, usure dynamique d'UP par baquet (`tours × mode moteur`), **Constructeurs vs. Clients**, **Cost Cap FIA**, heures **ATR/CFD** et quotas avec pénalités sur la grille |
| 👥 **Écurie, Staff & Stands** | 2 pilotes titulaires + réserviste, **7 rôles complets de staff technique**, affinité progressive Pilote–Ingénieur, entraînement interactif de l'**Équipe des Stands** et export `.txt` |
| 🔎 **Recrutement & Finances** | **Cellule de Recrutement (Scouting)** pour observer et recruter pilotes (`F2`/`F3`/libres) et personnel technique, plus trésorerie et contrats de sponsors |
| 🌍 **Admin · Saison et Circuits** | Catalogue réel de **64 circuits** (`F1 2000–2026` + tracés **FIA Grade 1** + **14 Ovales États-Unis/Canada** dont Indy 500) avec tracés 2D SVG et virages par secteur, importateur **Jolpica-F1** (`1950–aujourd'hui`) + presets hors ligne (`2026`, `2025`, `2005`, `1998`), presets d'Ères historiques, validateur global avec **Auto-Fix** et **Passage de Saison (`Rerater` + Changement de Règlement)** |
| 🔐 **Setup Initial et Sécurité Auth** | Création unique du premier `ADMIN` sur `/setup-admin` avec verrouillage permanent **HTTP 404**, rotation des refresh tokens, révocation `jti` et rate-limiting de connexion synchronisés dans **Redis** (avec bascule automatique en mémoire) |

---

## 🏁 Catalogue Complet des Circuits (64 Tracés 2D)

Tous les circuits disposent d'un profil physique complet (pondérations aérodynamiques haute/moyenne/basse vitesse, puissance, abrasion des pneus, difficulté de dépassement, probabilité de pluie/SC, zones DRS, setup idéal), de leurs **3 repères de virages réels par secteur (`S1/S2/S3`)** et d'une géométrie 2D SVG lissée pour le Race Center.

| Catégorie | Code | Total | Description |
| :--- | :--- | :---: | :--- |
| 🟢 **Calendrier F1 2025–2026** | `F1_CURRENT` | **24** | Tous les tracés du calendrier actuel, dont **Madring (Madrid – IFEMA 2026+)** |
| 🔵 **Historiques F1 2000–2025** | `F1_2000_2025` | **16** | Circuits ayant accueilli un Grand Prix entre 2000 et 2025 (Imola, Sepang, Hockenheim, Istanbul, Fuji, Sakhir Outer, etc.) |
| 🟡 **FIA Grade 1 sans GP (2000–2026)** | `GRADE_1_NON_F1` | **10** | Tracés homologués FIA Grade 1 aptes à la F1 sans course officielle en 2000–2026 (MotorLand Aragón, Jerez, Estoril, Fiorano, Buriram, etc.) |
| 🟣 **Ovales États-Unis / Canada** | `OVAL_NA` | **14** | **Indianapolis Oval (Indy 500 · F1 1950–1960)** + 10 ovales américains et 3 ovales asphaltés canadiens (physique d'aspiration sans DRS) |

### 🟢 Calendrier F1 2025–2026 (24 circuits · `F1_CURRENT`)

| # | Slug | Circuit | Pays | Tours | Longueur | DRS | Années F1 |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 1 | `bahrain` | Bahrain International Circuit (Sakhir) | Bahreïn | 57 | 5.412 km | 3 | 2004–2010, 2012–2026 |
| 2 | `jeddah` | Jeddah Corniche Circuit | Arabie saoudite | 50 | 6.174 km | 3 | 2021–2026 |
| 3 | `melbourne` | Albert Park Circuit (Melbourne) | Australie | 58 | 5.278 km | 4 | 1996–2019, 2022–2026 |
| 4 | `suzuka` | Suzuka International Racing Course | Japon | 53 | 5.807 km | 1 | 1987–2006, 2009–2019, 2022–2026 |
| 5 | `shanghai` | Shanghai International Circuit | Chine | 56 | 5.451 km | 2 | 2004–2019, 2024–2026 |
| 6 | `miami` | Miami International Autodrome | États-Unis | 57 | 5.412 km | 3 | 2022–2026 |
| 7 | `monaco` | Circuit de Monaco (Monte Carlo) | Monaco | 78 | 3.337 km | 1 | 1950, 1955–2019, 2021–2026 |
| 8 | `montreal` | Circuit Gilles-Villeneuve (Montreal) | Canada | 70 | 4.361 km | 3 | 1978–2008, 2010–2019, 2022–2026 |
| 9 | `barcelona` | Circuit de Barcelona-Catalunya | Espagne | 66 | 4.657 km | 2 | 1991–2026 |
| 10 | `spielberg` | Red Bull Ring (Spielberg) | Autriche | 71 | 4.318 km | 3 | 1997–2003, 2014–2026 |
| 11 | `silverstone` | Silverstone Circuit | Royaume-Uni | 52 | 5.891 km | 2 | 1950–2026 |
| 12 | `hungaroring` | Hungaroring (Budapest) | Hongrie | 70 | 4.381 km | 2 | 1986–2026 |
| 13 | `spa` | Circuit de Spa-Francorchamps | Belgique | 44 | 7.004 km | 2 | 1950–2026 |
| 14 | `zandvoort` | Circuit Zandvoort | Pays-Bas | 72 | 4.259 km | 2 | 1952–1985, 2021–2026 |
| 15 | `monza` | Autodromo Nazionale Monza | Italie | 53 | 5.793 km | 2 | 1950–2026 |
| 16 | `baku` | Baku City Circuit | Azerbaïdjan | 51 | 6.003 km | 2 | 2016–2019, 2021–2026 |
| 17 | `singapore` | Marina Bay Street Circuit | Singapour | 62 | 4.940 km | 4 | 2008–2019, 2022–2026 |
| 18 | `austin` | Circuit of the Americas (Austin) | États-Unis | 56 | 5.513 km | 2 | 2012–2019, 2021–2026 |
| 19 | `mexico` | Autódromo Hermanos Rodríguez | Mexique | 71 | 4.304 km | 3 | 1963–1992, 2015–2019, 2021–2026 |
| 20 | `interlagos` | Autódromo José Carlos Pace (Interlagos) | Brésil | 71 | 4.309 km | 2 | 1973–2019, 2021–2026 |
| 21 | `las-vegas` | Las Vegas Strip Circuit | États-Unis | 50 | 6.201 km | 2 | 2023–2026 |
| 22 | `lusail` | Lusail International Circuit (Qatar) | Qatar | 57 | 5.419 km | 1 | 2021, 2023–2026 |
| 23 | `abu-dhabi` | Yas Marina Circuit (Abu Dhabi) | Émirats arabes unis | 58 | 5.281 km | 2 | 2009–2026 |
| 24 | `madring` | Madring (Circuito de Madrid – IFEMA) | Espagne | 57 | 5.414 km | 2 | 2026+ |

### 🔵 Historiques F1 2000–2025 (16 circuits · `F1_2000_2025`)

| # | Slug | Circuit | Pays | Tours | Longueur | DRS | Années F1 |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 25 | `imola` | Autodromo Enzo e Dino Ferrari (Imola) | Italie | 63 | 4.909 km | 1 | 1980–2006, 2020–2025 |
| 26 | `sepang` | Sepang International Circuit | Malaisie | 56 | 5.543 km | 2 | 1999–2017 |
| 27 | `hockenheim` | Hockenheimring | Allemagne | 67 | 4.574 km | 3 | 1970–2006, 2008–2019 |
| 28 | `nurburgring` | Nürburgring GP-Strecke | Allemagne | 60 | 5.148 km | 2 | 1984–2007, 2009, 2011, 2020 |
| 29 | `magny-cours` | Circuit de Nevers Magny-Cours | France | 70 | 4.411 km | 2 | 1991–2008 |
| 30 | `indianapolis` | Indianapolis Motor Speedway (Road Course) | États-Unis | 73 | 4.192 km | 2 | 2000–2007 |
| 31 | `istanbul` | Intercity Istanbul Park | Turquie | 58 | 5.338 km | 2 | 2005–2011, 2020–2021 |
| 32 | `fuji` | Fuji Speedway | Japon | 67 | 4.563 km | 1 | 1976–1977, 2007–2008 |
| 33 | `valencia-street` | Valencia Street Circuit | Espagne | 57 | 5.419 km | 2 | 2008–2012 |
| 34 | `yeongam` | Korea International Circuit (Yeongam) | Corée du Sud | 55 | 5.615 km | 2 | 2010–2013 |
| 35 | `buddh` | Buddh International Circuit (Greater Noida) | Inde | 60 | 5.125 km | 2 | 2011–2013 |
| 36 | `sochi` | Sochi Autodrom | Russie | 53 | 5.848 km | 2 | 2014–2021 |
| 37 | `paul-ricard` | Circuit Paul Ricard (Le Castellet) | France | 53 | 5.842 km | 2 | 1971–1990, 2018–2022 |
| 38 | `mugello` | Autodromo Internazionale del Mugello | Italie | 59 | 5.245 km | 1 | 2020 |
| 39 | `portimao` | Autódromo Internacional do Algarve (Portimão) | Portugal | 66 | 4.653 km | 2 | 2020–2021 |
| 40 | `sakhir-outer` | Bahrain International Circuit — Outer (Sakhir) | Bahreïn | 87 | 3.543 km | 3 | 2020 (GP de Sakhir) |

### 🟡 FIA Grade 1 sans GP officiel en 2000–2026 (10 circuits · `GRADE_1_NON_F1`)

| # | Slug | Circuit | Pays | Tours | Longueur | DRS | Notes / Licence |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 41 | `motorland-aragon` | MotorLand Aragón (Alcañiz) | Espagne | 58 | 5.345 km | 2 | Sans GP officiel (FIA Grade 1) |
| 42 | `buriram` | Chang International Circuit (Buriram) | Thaïlande | 67 | 4.554 km | 3 | Sans GP officiel (FIA Grade 1) |
| 43 | `kuwait` | Kuwait Motor Town | Koweït | 55 | 5.609 km | 2 | Sans GP officiel (FIA Grade 1) |
| 44 | `dubai` | Dubai Autodrome (GP Circuit) | Émirats arabes unis | 57 | 5.390 km | 2 | Sans GP officiel (FIA Grade 1) |
| 45 | `igora-drive` | Igora Drive (Saint Petersburg) | Russie | 59 | 5.183 km | 2 | Sans GP officiel (FIA Grade 1) |
| 46 | `moscow-raceway` | Moscow Raceway | Russie | 77 | 3.955 km | 2 | Sans GP officiel (FIA Grade 1) |
| 47 | `hanoi` | Hanoi Street Circuit | Viêt Nam | 55 | 5.613 km | 3 | Sans GP officiel (Annulé 2020 · Grade 1) |
| 48 | `fiorano` | Pista di Fiorano (Maranello) | Italie | 102 | 2.997 km | 1 | Sans GP officiel (Piste d'essais FIA Grade 1) |
| 49 | `jerez` | Circuito de Jerez – Ángel Nieto | Espagne | 69 | 4.428 km | 2 | 1986–1997 (FIA Grade 1 · Sans GP 2000–2026) |
| 50 | `estoril` | Autódromo do Estoril | Portugal | 73 | 4.182 km | 2 | 1984–1996 (FIA Grade 1 · Sans GP 2000–2026) |

### 🟣 Ovales des États-Unis et du Canada (14 circuits · `OVAL_NA`)

| # | Slug | Circuit | Pays | Tours | Longueur | DRS | Type / Histoire |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| 51 | `indianapolis-oval` | Indianapolis Motor Speedway (Oval · Indy 500) | États-Unis | 200 | 4.023 km | 0 | 1950–1960 (Indy 500 · Championnat du Monde F1) |
| 52 | `daytona-oval` | Daytona International Speedway (Tri-Oval) | États-Unis | 120 | 4.023 km | 0 | Tri-ovale 2.5 mi (inclinaison 31°) |
| 53 | `talladega` | Talladega Superspeedway | États-Unis | 115 | 4.281 km | 0 | Tri-ovale 2.66 mi (inclinaison 33°) |
| 54 | `pocono` | Pocono Raceway (Tricky Triangle) | États-Unis | 125 | 4.023 km | 0 | Triangle 2.5 mi (IndyCar/NASCAR) |
| 55 | `michigan` | Michigan International Speedway | États-Unis | 125 | 3.219 km | 0 | D-ovale 2.0 mi (inclinaison 18°) |
| 56 | `texas-oval` | Texas Motor Speedway (Fort Worth) | États-Unis | 150 | 2.414 km | 0 | Quad-ovale 1.5 mi (IndyCar/NASCAR) |
| 57 | `homestead` | Homestead-Miami Speedway | États-Unis | 150 | 2.414 km | 0 | 1.5 mi à inclinaison progressive (IndyCar/NASCAR) |
| 58 | `gateway` | World Wide Technology Raceway (Gateway) | États-Unis | 160 | 2.012 km | 0 | 1.25 mi asymétrique (IndyCar) |
| 59 | `milwaukee` | Milwaukee Mile | États-Unis | 190 | 1.633 km | 0 | Mille plat classique (1903 · IndyCar) |
| 60 | `phoenix-oval` | Phoenix Raceway (Avondale Oval) | États-Unis | 190 | 1.609 km | 0 | 1.0 mi avec *dogleg* (IndyCar/NASCAR) |
| 61 | `iowa` | Iowa Speedway (Newton) | États-Unis | 210 | 1.439 km | 0 | Short track 0.875 mi (IndyCar) |
| 62 | `sanair` | Sanair Super Speedway (Saint-Pie) | Canada | 200 | 1.329 km | 0 | Tri-ovale Québec · CART IndyCar 1984–1986 |
| 63 | `jukasa` | Jukasa Motor Speedway (Cayuga) | Canada | 200 | 1.006 km | 0 | Short track Ontario · 0.625 mi (inclinaison 15°) |
| 64 | `delaware-speedway` | Delaware Speedway (Ontario) | Canada | 200 | 0.805 km | 0 | Demi-mille asphalté Ontario (1952) |

---

## 👥 Structure Complète d'Écurie (7 Rôles Spécialisés)

- **2 Pilotes Titulaires (+ Réserviste)** : 9 attributs (`Qua`, `Pac`, `Ovt`, `Def`, `Tyr`, `Wet`, `Str`, `Con`, `Fbk`), âge, potentiel, moral et contrat.
- **Directeur Technique** : responsable du développement technique global et de la conception mécanique (**Châssis** et **Suspension**).
- **Directeur Aérodynamique** : responsable de la conception aérodynamique et du contrôle qualité (**Aileron Avant**, **Aileron Arrière**, **Fond Plat** et **Pontons**).
- **Directeur Sportif** : opérations en piste et direction/entraînement de l'**Équipe des Stands** (`Vitesse`, `Sécurité`, `Équilibré`, `Récupération`).
- **2 Ingénieurs de Course** *(1 par pilote)* : fournissent le retour sur les 5 paramètres de Setup durant les Essais Libres (`EL1–EL3`) et coordonnent course et arrêts avec une affinité progressive Pilote–Ingénieur.
- **Équipe d'Ingénierie** : conçoit, fabrique et développe les pièces en gérant les heures **ATR (Soufflerie)**, **CFD** et le **Cost Cap FIA**.
- **Cellule de Recrutement (Scouting)** : supervise pilotes et staff technique pour révéler leurs attributs réels et autoriser les recrutements.
- **Équipe des Stands (Pit Crew)** : entraînable entre chaque GP en équilibrant temps d'arrêt de base, taux d'erreur et fatigue cumulée.

---

## 📄 Comment Jouer : Extraits Réels des Fichiers `.txt` (Flux Complet d'un GP)

Le cœur de **F1MS Modern** (héritier direct de l'écosystème classique **ESMS**) repose sur des fichiers `.txt` lisibles, éditables et vérifiables cryptographiquement. Tout peut être réalisé depuis le portail web ou en important/exportant directement les fichiers `.txt`.

### 1. Effectif d'Écurie (`mcl.txt`) — Monoplace, UP, Staff et Pilotes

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

**Que signifie chaque bloc ?**
- `PU ... | WORKS NO` : indique si l'écurie est **Constructeur Usine** (`WORKS YES`, autorisée à concevoir ICE/Turbo/ERS/Boîte) ou **Cliente** (`WORKS NO`, limitée aux cartographies ERS, au refroidissement et à la fiabilité).
- `CAR FW RW FLR SPD CHS SUS` : performance (`20–100`) des **6 pièces de la monoplace** (Aileron Avant, Aileron Arrière, Fond Plat, Pontons, Châssis et Suspension).
- `STAFF` et `PIT_CREW` : les 7 rôles du staff technique, l'affinité des 2 Ingénieurs de Course (`AFF`) et l'état de l'équipe des stands (temps de base, taux d'erreur et fatigue).
- `C1 / C2 / RES` : les 2 pilotes titulaires + réserviste avec leurs **9 attributs** (`Qua` qualification, `Pac` rythme, `Ovt` dépassement, `Def` défense, `Tyr` gestion des pneus, `Wet` pluie, `Str` départ, `Con` régularité, `Fbk` retour technique).

---

### 2. Feuille de Stratégie et Setup (`mclstr.txt` · Langage AST)

Avant chaque séance, chaque Team Principal soumet sa stratégie sous **confidentialité pré-séance** (invisible aux rivaux jusqu'à la fin du GP) :

```plaintext
TEAM MCL
CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 62,64,58,56,52
CAR 2 PIA | START_TYRE Soft   | PACE Push     | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,62,56,56,54

IF (SAFETY_CAR == TRUE OR VSC == TRUE) AND LAP >= 14 AND TYRE_WEAR >= 35 THEN ONCE PIT CAR 1 Hard
IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 1 Inter
IF TYRE_WEAR >= 72 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 2 Hard
IF TEAMMATE_BEHIND == TRUE AND GAP_BEHIND <= 0.8 AND PACE_DIFF >= 0.4 THEN ONCE TEAM_ORDER Swap
```

**Que contrôle chaque ligne ?**
- `CAR 1 / CAR 2` : gomme de départ (`Soft/Medium/Hard/Inter/Wet`), rythme initial (`PACE`), déploiement électrique (`ERS`), cartographie moteur (`ENGINE` : `Safe/Standard/Push`), carburant en kg (`FUEL`) et les **5 paramètres de `SETUP`** (`0–100` : aileron avant, aileron arrière, carrossage/stabilité, suspension/hauteur de caisse et différentiel/freins).
- `IF ... THEN [ONCE] ...` : règles conditionnelles évaluées tour par tour par le moteur AST (`SAFETY_CAR`, `VSC`, `WEATHER`, `TYRE_WEAR`, `LAP`, `TOTAL_LAPS`, `TEAMMATE_BEHIND`, `GAP_BEHIND`, `PACE_DIFF`, etc.) déclenchant des arrêts (`PIT`), changements de rythme/ERS/moteur ou consignes d'équipe (`TEAM_ORDER Swap / Hold`). `ONCE` garantit que la règle ne s'exécute qu'une seule fois.

---

### 3. Essais Libres (`EL1–EL3`) — Retour des 2 Ingénieurs de Course

Lors de la simulation des Essais Libres, chaque pilote roule avec le `SETUP` de son `*str.txt` et reçoit un diagnostic de son Ingénieur de Course pour affiner les réglages avant la fermeture du **Parc Fermé** en Qualifications :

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

**Comment cela influence-t-il le jeu ?**
- Plus l'attribut `Fbk` du pilote, le `setup_feedback` de l'ingénieur et leur **Affinité** sont élevés, plus la fenêtre conseillée est étroite et précise (`58–68` contre des plages nettement plus larges à faible affinité).
- Après lecture du retour d'Essais Libres, le manager peut ajuster les 5 valeurs de `SETUP` dans `*str.txt` (et relancer des essais si le règlement de la ligue l'autorise) avant les Qualifications afin d'approcher les 100 % de **Confiance Setup**, gagnant de précieux dixièmes au tour en Qualif et en Course.

---

### 4. Qualifications (`Q1 / Q2 / Q3`), Secteurs Violets et Grille de Départ (Extrait Réel `.txt`)

Une fois les Qualifications disputées, le **Parc Fermé** se verrouille et le rapport officiel `.txt` associe la grille officielle à une **chronique technique de qualification** détaillant les éliminés de Q1/Q2, les **secteurs violets** avec les vrais noms des virages du circuit et les pénalités de grille :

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

**Lecture rapide :**
- `Grid` indique la position réelle au départ après pénalités (`Pen.`, ex. `+10` pour un 5e moteur ICE), tandis que `Qual` reflète le classement brut `Q1 → Q2 → Q3`.
- Chacun des **64 circuits** intègre ses vrais virages par secteur (`S1/S2/S3`), personnalisant automatiquement la télémétrie de Qualifications comme le direct de la Course.

---

### 5. Direct Tour par Tour (`Équilibrée` / `Exhaustive`) et Classement Final

Avant de simuler le GP, le directeur de course choisit entre une narration **Équilibrée** (direct rythmé centré sur le Top 10, les duels, les arrêts décisifs, la météo et les moments clés) ou **Exhaustive** (toute la grille et tous les arrêts). Les deux modes garantissent des résultats physiques **100 % identiques** pour une même graine :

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

**Comment lire le tableau ?**
- `Tiempo / Gap` et `Vueltas` : le vainqueur affiche son temps total ; les pilotes pris un tour affichent automatiquement `+1 Vuelta` / `+N Vueltas` ainsi que leur nombre réel de tours parcourus.
- `VR` avec astérisque (`1:30.227*`) : meilleur tour violet de la course (+1 point bonus dans le Top 10 selon le règlement actif ; Hamilton inscrit ainsi `25 + 1 = 26` pts).
- `Pits` et `Compuestos` (`S->M`, `M->H`) : arrêts effectués et gommes slicks utilisées (vérifiant la règle FIA imposant au moins 2 composés secs sur piste sèche).
- `Rat` (`0.0–10.0`) : note éditoriale automatique selon le résultat, la remontée (`Grid → Pos`), le rythme et les erreurs.

---

### 6. Chronique Éditoriale et Certificat Antifraude (`F1MS SECURITY SEAL`)

La fin du fichier `.txt` génère automatiquement une **chronique journalistique variée et déterministe en 6 blocs** (intégrant les vrais virages du circuit, le décompte des dépassements/défenses/retardataires et les secteurs violets de qualification) accompagnée du **sceau cryptographique chaîné HMAC-SHA256** empêchant de relancer ou modifier une simulation dans une ligue en ligne :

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

**Pourquoi ce certificat est-il essentiel en ligue ?**
- Chaque GP ne peut être simulé **qu'une seule fois** (toute tentative de re-simulation renvoie `HTTP 409` et est enregistrée dans `blocked_resim_attempts`).
- Chaque sceau chaîne le `Eslabon de Cadena` du GP précédent avec la `Huella Pre-GP` (monoplaces et stratégies) et la `Huella de Resultados`. N'importe quel participant peut coller le `.txt` publié dans l'auditeur du **Race Center** (`/api/grand-prix/{gp_id}/verify-txt` et `/verify-integrity`) pour confirmer au bit près que le fichier n'a été ni modifié ni re-simulé.

---

## ⚡ Architecture, Performances et Exploitation en Production

- **Requêtes optimisées avec `defer()` et chargement à la demande** : les listes de championnat (`/overview`, `/rollover`), audits et stratégies excluent les blobs lourds (`snapshots_json`, `txt_report`, `events_json`) ; `GET /api/grand-prix/{gp_id}?include_snapshots=false` évite au Muret des Stands de télécharger la télémétrie tour par tour.
- **Compression et cache HTTP** : `GZipMiddleware` (FastAPI) et `gzip on` (Nginx) compressent les réponses JSON/texte/SVG >1 kB ; `GET /api/circuits` publie `Cache-Control: public, max-age=3600`.
- **Boucle d'événements libre et SQLite durci** : le moteur physique et le rendu `.txt` s'exécutent dans des threads via `asyncio.to_thread(...)`, et les connexions SQLite appliquent automatiquement `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `synchronous=NORMAL` et `busy_timeout=5000`.
- **Observabilité et healthcheck réel** : `GET /api/health` vérifie la connectivité réelle à la base de données (`SELECT 1`, renvoyant `503` si dégradée) et un middleware ASGI pur ajoute `X-Process-Time` tout en journalisant les requêtes lentes (`>= 500 ms`).
- **Portail Web léger et résilient** : chargement différé (`React.lazy` + `Suspense`) des 6 vues secondaires, état synchronisé dans l'URL (`?tab=...&champ=...&gp=...`), `ErrorBoundary` de récupération et alertes accessibles (`aria-live`).
- **Authentification prête pour le multi-worker** : la révocation de jetons (`jti`) et le rate-limiting de `/api/auth/login` sont partagés via **Redis** entre réplicas API avec backoff automatique et bascule transparente en mémoire en développement/tests.

---

## 🚀 Démarrage Rapide en Local (1-Clic sous Windows)

1. Installez **Python 3.11+** et **Node.js 20 LTS+**.
2. Exécutez **`start-local.bat`** (ou `.\start-local.ps1` dans PowerShell) :

```powershell
.\start-local.ps1
```

Paramètres optionnels :
```powershell
.\start-local.ps1 -SeedDemo       # Génère automatiquement une saison F1 2025 de démonstration
.\start-local.ps1 -ForceRestart   # Redémarre les processus existants sur les ports 8000 / 5173
.\start-local.ps1 -NoBrowser      # N'ouvre pas le navigateur automatiquement
```

---

## 🛠️ Environnement Docker (PostgreSQL 16 + Redis 7 + Worker ARQ + Stack Complète)

```bash
cp .env.example .env
# Option A : Infrastructure seule (Postgres + Redis) pour le développement local
docker compose up -d
uv sync --dev

# Appliquer les migrations Alembic
uv run --directory apps/api alembic upgrade head

# Terminal 1 : API FastAPI
uv run uvicorn f1ms_api.main:app --reload --port 8000

# Terminal 2 : Worker ARQ (pour /api/grand-prix/{gp_id}/simulate-race-async)
uv run arq f1ms_worker.tasks.WorkerSettings

# Terminal 3 : Frontend React Broadcast F1
cd apps/web && npm install && npm run dev

# Option B : Stack complète en conteneurs (Postgres + Redis + API + Worker + Web Nginx sur :8080)
docker compose --profile full up -d --build
```

---

## 🧪 Tests et Qualité de Code

```bash
# Lint Python (Ruff)
uv run ruff check packages apps

# Vérification des migrations Alembic sur une base SQLite vierge
uv run --directory apps/api alembic upgrade head

# Tests Python — 36 tests (moteur F1, 64 circuits/importateurs, API E2E, Auth Redis et worker ARQ)
APP_ENV=test uv run pytest -v

# Tests Frontend — 12 tests (Vitest + Testing Library)
npm --prefix apps/web test

# Build de production avec code-splitting (TypeScript + Vite)
npm --prefix apps/web run build
```

---

## 📃 Licence

Ce projet est distribué sous licence [MIT](LICENSE).

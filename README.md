# 🏎️ F1MS Modern – Simulador de Fórmula 1 y Portal de Campeonato

![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white&style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688?logo=fastapi&logoColor=white&style=flat-square)
![React](https://img.shields.io/badge/React%20%2B%20TypeScript-Vite-61DAFB?logo=react&logoColor=0b1320&style=flat-square)
![Database](https://img.shields.io/badge/DB-SQLite%20%7C%20PostgreSQL%2016-336791?logo=postgresql&logoColor=white&style=flat-square)
![Integrity](https://img.shields.io/badge/Antifraude-HMAC--SHA256-f59e0b?style=flat-square)

**F1MS Modern** es una plataforma completa de gestión integral de escuderías de Fórmula 1 y simulación determinista de Grandes Premios. Inspirada en la arquitectura de **ESMS Modern**, combina un **motor determinista puro en Python**, una **API REST/WebSocket con FastAPI** y un **portal web Broadcast F1 Telemetry en React + TypeScript**, manteniendo compatibilidad de importación/exportación mediante archivos `.txt` y hojas de estrategia `*str.txt`.

---

## 🧩 Módulos Incluidos

| Módulo | Descripción |
| :--- | :--- |
| 🏆 **Mundial (WDC / WCC)** | Mundial de Pilotos y Constructores simultáneos, calendario con formatos Estándar/Sprint y simulación flexible por sesiones o GP completo |
| 📺 **Race Center 2D** | **Mapa 2D SVG del circuito** animado por WebSocket (`1x/2x/5x/Instant`), Timing Tower TV, gráfica de Stints/Compuestos, Crónica Editorial (6 secciones), reporte `.txt` y **Sello SHA-256** |
| 🎛️ **Muro de Boxes (`*str.txt`)** | Setup de 5 parámetros con feedback en vivo de los **2 Ingenieros de Carrera** en Libres (`0–100%`), constructor visual **AST** (`ONCE`, `AND`, `OR`, `NOT`), editor `*str.txt` y secreto pre-sesión |
| 🏭 **Fábrica & I+D (UP)** | Diseño, Fabricación e Investigación de **6 piezas de coche** y **4 componentes de Unidad de Potencia**, **Fabricantes vs. Clientes**, **Cost Cap FIA**, horas **ATR/CFD** y cupos con sanciones en parrilla |
| 👥 **Escudería, Staff & Boxes** | 2 pilotos titulares + reserva, **7 roles de cuerpo técnico completo**, afinidad Piloto–Ingeniero, entrenamiento interactivo del **Equipo de Boxes** y exportación `.txt` |
| 🔎 **Perfilado & Finanzas** | **Equipo de Perfilado (Scouting)** para ojear y fichar pilotos (`F2`/`F3`/libres) y personal técnico, más tesorería y contratos de patrocinadores |
| 🌍 **Admin · Temporada y Circuitos** | Catálogo real de **26 circuitos** con trazados 2D SVG, importador **Jolpica-F1** (`1950–actualidad`) + presets offline (`2025`, `2005`, `1998`), presets de Eras históricas, validador global con **Auto-Fix** y **Salto de Temporada (`Rerater` + Cambio de Reglamento)** |
| 🔐 **Setup Inicial (`/setup-admin`)** | Alta única del primer `ADMIN` con bloqueo permanente **HTTP 404 Not Found** |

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

## 📜 Lenguaje AST del Muro de Boxes (`*str.txt`)

```plaintext
TEAM MCL
CAR 1 NOR | START_TYRE Medium | PACE Standard | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 62,64,58,56,52
CAR 2 PIA | START_TYRE Soft   | PACE Push     | ERS Neutral | ENGINE Standard | FUEL 104.0 | SETUP 60,62,56,56,54

IF (SAFETY_CAR == TRUE OR VSC == TRUE) AND LAP >= 14 AND TYRE_WEAR >= 35 THEN ONCE PIT CAR 1 Hard
IF WEATHER == WET AND TYRE_COMPOUND != Inter AND TYRE_COMPOUND != Wet THEN PIT CAR 1 Inter
IF TYRE_WEAR >= 72 AND LAP < TOTAL_LAPS - 5 THEN PIT CAR 2 Hard
IF TEAMMATE_BEHIND == TRUE AND GAP_BEHIND <= 0.8 AND PACE_DIFF >= 0.4 THEN ONCE TEAM_ORDER Swap
```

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

## 🛠️ Entorno Docker (PostgreSQL 16 + Redis 7 + Worker ARQ)

```bash
cp .env.example .env
docker compose up -d
uv sync --dev

# Terminal 1: API FastAPI
uv run uvicorn f1ms_api.main:app --reload --port 8000

# Terminal 2: Worker ARQ (opcional)
uv run arq f1ms_worker.tasks.WorkerSettings

# Terminal 3: Frontend React Broadcast F1
cd apps/web && npm install && npm run dev
```

---

## 🧪 Pruebas y Calidad de Código

```bash
# Lint Python (Ruff)
uv run ruff check packages apps

# Tests Python (motor F1, importadores/circuitos, API E2E y worker)
APP_ENV=test uv run pytest -v

# Tests Frontend (Vitest + Testing Library)
npm --prefix apps/web test

# Build de producción (TypeScript + Vite)
npm --prefix apps/web run build
```

---

## 📃 Licencia

Este proyecto se distribuye bajo la licencia [MIT](LICENSE).

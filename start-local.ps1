<#
.SYNOPSIS
    Arranca F1MS Modern en local (Backend FastAPI + Base de Datos SQLite + Frontend Vite) con un solo clic.
#>
param(
    [int]$ApiPort = 8000,
    [int]$WebPort = 5173,
    [switch]$NoBrowser,
    [switch]$SeedDemo,
    [switch]$ForceRestart
)

$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
    $RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
}
if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
    $RepoRoot = (Get-Location).Path
}
Set-Location $RepoRoot

Write-Host "============================================================" -ForegroundColor Red
Write-Host "   F1MS MODERN - LANZADOR LOCAL 1-CLICK (API + WEB + DB)    " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Red

$DbPath = ($RepoRoot -replace "\\", "/") + "/f1ms_dev.db"
if (-not $env:APP_ENV) { $env:APP_ENV = "development" }
if (-not $env:DATABASE_URL) { $env:DATABASE_URL = "sqlite+aiosqlite:///$DbPath" }
if (-not $env:CORS_ORIGINS) { $env:CORS_ORIGINS = "http://localhost:$WebPort,http://127.0.0.1:$WebPort" }

Write-Host "[1/5] Entorno configurado:" -ForegroundColor Yellow
Write-Host "      APP_ENV      = $($env:APP_ENV)"
Write-Host "      DATABASE_URL = $($env:DATABASE_URL)"

function Find-SystemPython {
    $candidates = @(
        @{ Exe = "python"; Args = @() },
        @{ Exe = "py"; Args = @("-3") },
        @{ Exe = "python3"; Args = @() }
    )
    foreach ($cand in $candidates) {
        $cmd = Get-Command $cand.Exe -ErrorAction SilentlyContinue
        if ($null -eq $cmd) { continue }
        try {
            $verOut = & $cand.Exe @($cand.Args + @("-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")) 2>$null
            if ($LASTEXITCODE -eq 0 -and $verOut -match "^(\d+)\.(\d+)$") {
                $maj = [int]$Matches[1]
                $min = [int]$Matches[2]
                if ($maj -gt 3 -or ($maj -eq 3 -and $min -ge 11)) {
                    return $cand
                }
            }
        } catch {
            continue
        }
    }
    return $null
}

$VenvDir = Join-Path $RepoRoot ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$HasUv = $null -ne (Get-Command uv -ErrorAction SilentlyContinue)

if (-not (Test-Path $VenvPython)) {
    Write-Host "[2/5] Creando entorno virtual Python (.venv)..." -ForegroundColor Yellow
    $sysPy = Find-SystemPython
    if ($null -ne $sysPy) {
        & $sysPy.Exe @($sysPy.Args + @("-m", "venv", $VenvDir))
    } elseif ($HasUv) {
        & uv venv $VenvDir
    } else {
        throw "No se encontro Python 3.11+ instalado en el sistema."
    }
}

Write-Host "[2/5] Comprobando librerias de Python requeridas..." -ForegroundColor Yellow

$CheckPythonDepsScript = @'
import importlib
import sys

REQUIRED_PACKAGES = [
    ("fastapi", "fastapi>=0.115"),
    ("uvicorn", "uvicorn[standard]>=0.32"),
    ("pydantic", "pydantic>=2.9"),
    ("pydantic_settings", "pydantic-settings>=2.6"),
    ("sqlalchemy", "sqlalchemy[asyncio]>=2.0.36"),
    ("aiosqlite", "aiosqlite>=0.20"),
    ("alembic", "alembic>=1.14"),
    ("asyncpg", "asyncpg>=0.30"),
    ("psycopg", "psycopg[binary]>=3.2"),
    ("redis", "redis>=5.2"),
    ("arq", "arq>=0.26.1"),
    ("jwt", "pyjwt>=2.9"),
    ("pwdlib", "pwdlib[argon2]>=0.2.1"),
    ("argon2", "pwdlib[argon2]>=0.2.1"),
    ("multipart", "python-multipart>=0.0.17"),
    ("httpx", "httpx>=0.28"),
]

LOCAL_PACKAGES = [
    ("f1ms_engine", "packages/f1ms_engine"),
    ("f1ms_importers", "packages/f1ms_importers"),
    ("f1ms_api", "apps/api"),
    ("f1ms_worker", "apps/worker"),
]

missing_pip = []
for mod_name, pip_spec in REQUIRED_PACKAGES:
    try:
        importlib.import_module(mod_name)
    except Exception:
        if pip_spec not in missing_pip:
            missing_pip.append(pip_spec)

missing_local = []
for mod_name, rel_path in LOCAL_PACKAGES:
    try:
        importlib.import_module(mod_name)
    except Exception:
        missing_local.append(rel_path)

if not missing_pip and not missing_local:
    print("ALL_OK")
    sys.exit(0)

if missing_pip:
    print("MISSING_PIP:" + "|".join(missing_pip))
if missing_local:
    print("MISSING_LOCAL:" + "|".join(missing_local))
sys.exit(2)
'@

$checkOutput = $CheckPythonDepsScript | & $VenvPython -
if ($LASTEXITCODE -ne 0) {
    $missingPipSpecs = @()
    $missingLocalPaths = @()
    foreach ($line in @($checkOutput)) {
        if ($line -like "MISSING_PIP:*") { $missingPipSpecs = ($line.Substring(12)) -split "\|" | Where-Object { $_ -ne "" } }
        if ($line -like "MISSING_LOCAL:*") { $missingLocalPaths = ($line.Substring(14)) -split "\|" | Where-Object { $_ -ne "" } }
    }
    & $VenvPython -m pip --version >$null 2>&1
    if ($LASTEXITCODE -ne 0) { & $VenvPython -m ensurepip --upgrade }
    if ($missingPipSpecs.Count -gt 0) {
        & $VenvPython -m pip install --upgrade pip --quiet
        & $VenvPython -m pip install @missingPipSpecs
    }
    if ($missingLocalPaths.Count -gt 0) {
        $editableArgs = @("install")
        foreach ($rel in @("packages/f1ms_engine", "packages/f1ms_importers", "apps/api", "apps/worker")) {
            $editableArgs += @("-e", (Join-Path $RepoRoot ($rel -replace "/", "\")))
        }
        & $VenvPython -m pip @editableArgs
    }
}

$WebDir = Join-Path $RepoRoot "apps\web"
if (-not (Test-Path (Join-Path $WebDir "node_modules"))) {
    Write-Host "[3/5] Instalando dependencias de frontend (npm install)..." -ForegroundColor Yellow
    & npm.cmd --prefix $WebDir install
} else {
    Write-Host "[3/5] Dependencias de frontend listas." -ForegroundColor Green
}

function Test-ApiHealth {
    param([int]$Port)
    try {
        $res = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/health" -Method Get -TimeoutSec 2
        return ($null -ne $res -and $res.status -eq "ok")
    } catch { return $false }
}

if ($ForceRestart) {
    foreach ($p in @($ApiPort, $WebPort)) {
        $conns = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue
        foreach ($c in @($conns)) {
            if ($c.OwningProcess -gt 0) { Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue }
        }
    }
}

$ApiProc = $null
if (-not (Test-ApiHealth -Port $ApiPort)) {
    Write-Host "[4/5] Iniciando Backend FastAPI en http://127.0.0.1:$ApiPort ..." -ForegroundColor Yellow
    $ApiArgs = @(
        "-m", "uvicorn", "f1ms_api.main:app",
        "--host", "127.0.0.1", "--port", "$ApiPort", "--reload",
        "--reload-dir", "`"$(Join-Path $RepoRoot 'apps\api\src')`"",
        "--reload-dir", "`"$(Join-Path $RepoRoot 'packages')`""
    )
    $ApiProc = Start-Process -FilePath $VenvPython -ArgumentList $ApiArgs -WorkingDirectory $RepoRoot -PassThru -NoNewWindow
    $Ready = $false
    for ($i = 0; $i -lt 50; $i++) {
        if ($ApiProc.HasExited) { throw "FastAPI termino prematuramente con codigo $($ApiProc.ExitCode)." }
        if (Test-ApiHealth -Port $ApiPort) { $Ready = $true; break }
        Start-Sleep -Milliseconds 300
    }
    if (-not $Ready) { throw "Tiempo de espera agotado aguardando a /api/health" }
}

if ($SeedDemo) {
    try {
        Invoke-RestMethod -Uri "http://127.0.0.1:$ApiPort/api/championships/demo-seed" -Method Post -TimeoutSec 15 | Out-Null
        Write-Host "      Temporada Demo F1 sembrada." -ForegroundColor Green
    } catch {
        Write-Host "      Aviso seed demo: $($_.Exception.Message)" -ForegroundColor DarkYellow
    }
}

Write-Host "[5/5] Iniciando Portal Broadcast F1 en http://localhost:$WebPort ..." -ForegroundColor Yellow
$ErrorActionPreference = "Continue"
try {
    if (-not $NoBrowser) {
        & npm.cmd --prefix $WebDir run dev -- --port $WebPort --open
    } else {
        & npm.cmd --prefix $WebDir run dev -- --port $WebPort
    }
} finally {
    if ($null -ne $ApiProc -and -not $ApiProc.HasExited) {
        cmd /c "taskkill /PID $($ApiProc.Id) /T /F >nul 2>&1"
    }
}

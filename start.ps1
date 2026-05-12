<#
.SYNOPSIS
  PolyBrief one-touch start (Windows / PowerShell).

.DESCRIPTION
  Verifies Python 3.11+ and Node 18+ are installed; creates the backend
  virtualenv and installs Python deps; installs frontend npm deps; copies
  .env files from .env.example; pre-downloads ML models; then starts the
  FastAPI backend (uvicorn :8000) and Vite frontend (:5173) and opens the
  browser.

  Stop both servers by closing the spawned windows or pressing Ctrl-C in
  this script's window.

.EXAMPLE
  PS> .\start.ps1
#>

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $ProjectRoot

function Say($msg)  { Write-Host "==> $msg" -ForegroundColor Cyan }
function Ok($msg)   { Write-Host " ✓  $msg" -ForegroundColor Green }
function Warn($msg) { Write-Host " !  $msg" -ForegroundColor Yellow }
function Die($msg)  { Write-Host " ✗  $msg" -ForegroundColor Red; exit 1 }

# ---------- 1. Find Python 3.11+ ----------

function Find-Python {
  $candidates = @('py -3.11', 'py -3.12', 'py -3.13', 'py -3', 'python3.11', 'python3', 'python')
  foreach ($cmd in $candidates) {
    try {
      $parts = $cmd -split ' '
      $exe = $parts[0]; $args = $parts[1..($parts.Length-1)]
      $ver = & $exe @args -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
      if ($LASTEXITCODE -eq 0 -and $ver) {
        $parsed = [Version]$ver
        if ($parsed.Major -eq 3 -and $parsed.Minor -ge 11) {
          return @{ Exe = $exe; Args = $args; Version = $ver }
        }
      }
    } catch { }
  }
  return $null
}

$py = Find-Python
if (-not $py) {
  Write-Host @"
Python 3.11 or newer is required.

  Download installer: https://www.python.org/downloads/windows/
  During install, check 'Add python.exe to PATH'.

Then close and re-open this terminal and run start.bat again.
"@ -ForegroundColor Red
  exit 1
}
Ok "Found Python $($py.Version) via '$($py.Exe) $($py.Args -join ' ')'"

# ---------- 2. Check Node ----------

try {
  $nodeVer = (& node -v) 2>$null
} catch { $nodeVer = $null }
if (-not $nodeVer) {
  Write-Host @"
Node.js is required. Install Node 18 or newer:

  Download installer: https://nodejs.org/en/download

Then close and re-open this terminal and run start.bat again.
"@ -ForegroundColor Red
  exit 1
}
Ok "Found Node $nodeVer"

# ---------- 3. Backend venv + deps ----------

$venvPath = Join-Path $ProjectRoot 'backend\.venv'
$venvPython = Join-Path $venvPath 'Scripts\python.exe'
$venvActivate = Join-Path $venvPath 'Scripts\Activate.ps1'
$depsMarker = Join-Path $venvPath '.deps_installed'

if (-not (Test-Path $venvPython)) {
  Say "Creating Python virtual environment at backend\.venv"
  & $py.Exe @($py.Args) -m venv $venvPath
  if ($LASTEXITCODE -ne 0) { Die "venv creation failed" }
}

if (-not (Test-Path $depsMarker)) {
  Say "Installing backend dependencies (a few minutes the first time)"
  & $venvPython -m pip install --upgrade pip --quiet
  Push-Location (Join-Path $ProjectRoot 'backend')
  & $venvPython -m pip install -e ".[dev]" --quiet
  $rc = $LASTEXITCODE
  Pop-Location
  if ($rc -ne 0) { Die "pip install failed" }
  New-Item -ItemType File -Path $depsMarker | Out-Null
  Ok "Backend deps installed"
} else {
  Ok "Backend deps already installed"
}

# ---------- 4. .env files ----------

$backendEnv = Join-Path $ProjectRoot 'backend\.env'
$frontendEnv = Join-Path $ProjectRoot 'frontend\.env'
if (-not (Test-Path $backendEnv)) {
  Copy-Item (Join-Path $ProjectRoot 'backend\.env.example') $backendEnv
  Ok "Created backend\.env"
}
if (-not (Test-Path $frontendEnv)) {
  Copy-Item (Join-Path $ProjectRoot 'frontend\.env.example') $frontendEnv
  Ok "Created frontend\.env"
}

# ---------- 5. Frontend node_modules ----------

$nodeModules = Join-Path $ProjectRoot 'frontend\node_modules'
if (-not (Test-Path $nodeModules)) {
  Say "Installing frontend dependencies (npm)"
  Push-Location (Join-Path $ProjectRoot 'frontend')
  & npm install --silent
  $rc = $LASTEXITCODE
  Pop-Location
  if ($rc -ne 0) { Die "npm install failed" }
  Ok "Frontend deps installed"
} else {
  Ok "Frontend deps already installed"
}

# ---------- 6. Preload ML models ----------

Say "Preloading ML models (skips files already in the Hugging Face cache)"
& $venvPython (Join-Path $ProjectRoot 'scripts\download_models.py')
if ($LASTEXITCODE -ne 0) { Die "model preload failed" }

# ---------- 7. Start servers ----------

Say "Starting backend on http://localhost:8000"
$backendCmd = "cd `"$ProjectRoot\backend`" ; & `"$venvPython`" -m uvicorn app.main:app --port 8000"
$backendProc = Start-Process powershell -ArgumentList '-NoExit', '-Command', $backendCmd -PassThru -WindowStyle Normal

Say "Starting frontend on http://localhost:5173"
$frontendCmd = "cd `"$ProjectRoot\frontend`" ; npm run dev"
$frontendProc = Start-Process powershell -ArgumentList '-NoExit', '-Command', $frontendCmd -PassThru -WindowStyle Normal

Start-Sleep -Seconds 4
Start-Process 'http://localhost:5173'

Write-Host ""
Write-Host "PolyBrief is running." -ForegroundColor Green
Write-Host "  Frontend: http://localhost:5173"
Write-Host "  Backend:  http://localhost:8000  (API docs at /docs)"
Write-Host ""
Write-Host "Two PowerShell windows opened — one per server."
Write-Host "Close those windows (or Ctrl-C inside them) to stop the servers."
Write-Host ""
Write-Host "Press Enter to close this launcher window..."
[void][System.Console]::ReadLine()

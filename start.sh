#!/usr/bin/env bash
#
# PolyBrief one-touch start (macOS / Linux).
# Run from the project root:   ./start.sh
#
# What it does:
#   1. Verifies python3.11 and node are installed
#   2. Creates backend/.venv if missing and installs Python deps
#   3. Installs frontend node_modules if missing
#   4. Copies .env from .env.example if missing
#   5. Pre-downloads ML models (skips if already cached)
#   6. Starts backend (uvicorn :8000) and frontend (vite :5173) in parallel
#   7. Opens http://localhost:5173 in your browser
#
# Stop both servers with Ctrl-C.

set -u  # treat unset vars as errors

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

say()  { printf "${CYAN}==>${NC} %s\n" "$*"; }
ok()   { printf "${GREEN}✓${NC}  %s\n" "$*"; }
warn() { printf "${YELLOW}!${NC}  %s\n" "$*"; }
die()  { printf "${RED}✗${NC}  %s\n" "$*" 1>&2; exit 1; }

# ---------- 1. Check prerequisites ----------

PY=""
for candidate in python3.11 python3.12 python3.13 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    ver=$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || echo "0.0")
    major=${ver%.*}; minor=${ver#*.}
    if [ "$major" = "3" ] && [ "$minor" -ge 11 ]; then
      PY="$candidate"
      break
    fi
  fi
done

if [ -z "$PY" ]; then
  cat <<EOF >&2
Python 3.11 or newer is required.

  macOS:    brew install python@3.11
  Linux:    sudo apt install python3.11 python3.11-venv  (Debian/Ubuntu)
            sudo dnf install python3.11                  (Fedora/RHEL)
EOF
  exit 1
fi
ok "Found Python: $PY ($("$PY" -V))"

if ! command -v node >/dev/null 2>&1; then
  cat <<EOF >&2
Node.js is required. Install Node 18 or newer.

  macOS:    brew install node
  Linux:    https://nodejs.org/en/download/package-manager
EOF
  exit 1
fi
ok "Found Node: $(node -v)"

# ---------- 2. Backend venv + deps ----------

if [ ! -d backend/.venv ]; then
  say "Creating Python virtual environment at backend/.venv"
  "$PY" -m venv backend/.venv || die "venv creation failed"
fi

# shellcheck disable=SC1091
source backend/.venv/bin/activate

if [ ! -f backend/.venv/.deps_installed ]; then
  say "Installing backend dependencies (this can take a few minutes the first time)"
  python -m pip install --upgrade pip --quiet
  (cd backend && pip install -e ".[dev]" --quiet) || die "pip install failed"
  touch backend/.venv/.deps_installed
  ok "Backend deps installed"
else
  ok "Backend deps already installed"
fi

# ---------- 3. .env files ----------

if [ ! -f backend/.env ]; then
  cp backend/.env.example backend/.env
  ok "Created backend/.env"
fi
if [ ! -f frontend/.env ]; then
  cp frontend/.env.example frontend/.env
  ok "Created frontend/.env"
fi

# ---------- 4. Frontend node_modules ----------

if [ ! -d frontend/node_modules ]; then
  say "Installing frontend dependencies (npm)"
  (cd frontend && npm install --silent) || die "npm install failed"
  ok "Frontend deps installed"
else
  ok "Frontend deps already installed"
fi

# ---------- 5. Preload ML models ----------

say "Preloading ML models (uses ~/.cache/huggingface — skips cached files)"
python scripts/download_models.py || die "model preload failed"

# ---------- 6. Start servers ----------

cleanup() {
  echo
  say "Shutting down..."
  if [ -n "${BACKEND_PID:-}" ]; then kill "$BACKEND_PID" 2>/dev/null || true; fi
  if [ -n "${FRONTEND_PID:-}" ]; then kill "$FRONTEND_PID" 2>/dev/null || true; fi
  wait 2>/dev/null || true
  ok "Stopped"
}
trap cleanup EXIT INT TERM

say "Starting backend on http://localhost:8000"
(cd backend && uvicorn app.main:app --port 8000) &
BACKEND_PID=$!

say "Starting frontend on http://localhost:5173"
(cd frontend && npm run dev) &
FRONTEND_PID=$!

# Give them a moment to boot, then open the browser.
sleep 4
if command -v open >/dev/null 2>&1; then
  open "http://localhost:5173" 2>/dev/null || true
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://localhost:5173" 2>/dev/null || true
fi

printf "\n${GREEN}PolyBrief is running.${NC}\n"
printf "  Frontend: http://localhost:5173\n"
printf "  Backend:  http://localhost:8000  (API docs at /docs)\n\n"
printf "Press Ctrl-C to stop both servers.\n\n"

wait

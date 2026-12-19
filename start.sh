#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="${ROOT_DIR}/backend"
FRONTEND_DIR="${ROOT_DIR}/frontend"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-8765}"
VITE_DEV_PORT="${VITE_DEV_PORT:-5173}"

BACKEND_PID=""
FRONTEND_PID=""
CLEANED_UP=0

stop_tree() {
  local pid="$1"
  if [[ -z "${pid}" ]] || ! kill -0 "${pid}" 2>/dev/null; then
    return 0
  fi
  if command -v pkill >/dev/null 2>&1; then
    pkill -TERM -P "${pid}" 2>/dev/null || true
  fi
  kill -TERM "${pid}" 2>/dev/null || true

  local i=0
  while kill -0 "${pid}" 2>/dev/null && [[ $i -lt 20 ]]; do
    sleep 0.1
    i=$((i + 1))
  done

  if kill -0 "${pid}" 2>/dev/null; then
    if command -v pkill >/dev/null 2>&1; then
      pkill -KILL -P "${pid}" 2>/dev/null || true
    fi
    kill -KILL "${pid}" 2>/dev/null || true
  fi
  wait "${pid}" 2>/dev/null || true
}

cleanup() {
  if [[ "${CLEANED_UP}" -eq 1 ]]; then
    return 0
  fi
  CLEANED_UP=1
  trap - EXIT INT TERM
  echo ""
  echo "[UltraLow Voice Lab] Stopping services..."
  stop_tree "${FRONTEND_PID}"
  stop_tree "${BACKEND_PID}"
}

on_signal() {
  cleanup
  exit 130
}

trap cleanup EXIT
trap on_signal INT TERM

for bin in ffmpeg python3 node npm; do
  if ! command -v "${bin}" >/dev/null 2>&1; then
    echo "[Error] Required tool '${bin}' not found on PATH." >&2
    exit 1
  fi
done

if ! python3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"; then
  echo "[Error] Python 3.10+ is required." >&2
  exit 1
fi

VENV_PY="${BACKEND_DIR}/.venv/bin/python"
if [[ ! -x "${VENV_PY}" ]]; then
  echo "[Setup] Creating Python virtualenv..."
  python3 -m venv "${BACKEND_DIR}/.venv"
fi

if ! "${VENV_PY}" -c "import fastapi, uvicorn, torch, transformers, soundfile" 2>/dev/null; then
  echo "[Setup] Installing backend Python dependencies..."
  "${BACKEND_DIR}/.venv/bin/pip" install --upgrade pip
  "${BACKEND_DIR}/.venv/bin/pip" install -r "${BACKEND_DIR}/requirements.txt"
fi

if [[ ! -x "${FRONTEND_DIR}/node_modules/.bin/vite" ]]; then
  echo "[Setup] Installing frontend dependencies..."
  (cd "${FRONTEND_DIR}" && npm install --no-audit --no-fund)
fi

echo "[Start] Backend API on http://${BACKEND_HOST}:${BACKEND_PORT}"
(
  cd "${BACKEND_DIR}"
  exec env BACKEND_HOST="${BACKEND_HOST}" BACKEND_PORT="${BACKEND_PORT}" \
    "${VENV_PY}" -m uvicorn main:app --host "${BACKEND_HOST}" --port "${BACKEND_PORT}"
) &
BACKEND_PID=$!

echo "[Start] Frontend UI on http://localhost:${VITE_DEV_PORT}"
(
  cd "${FRONTEND_DIR}"
  exec env VITE_API_TARGET="http://${BACKEND_HOST}:${BACKEND_PORT}" VITE_DEV_PORT="${VITE_DEV_PORT}" \
    "${FRONTEND_DIR}/node_modules/.bin/vite"
) &
FRONTEND_PID=$!

echo ""
echo "================================================================"
echo "  UltraLow Voice Lab is running!"
echo "  Open: http://localhost:${VITE_DEV_PORT}"
echo "  Press Ctrl+C to stop both backend and frontend."
echo "================================================================"

# Bash 3.2-compatible supervisor loop (exits if either process stops)
while kill -0 "${BACKEND_PID}" 2>/dev/null && kill -0 "${FRONTEND_PID}" 2>/dev/null; do
  sleep 0.5
done

if ! kill -0 "${BACKEND_PID}" 2>/dev/null; then
  echo "[Error] Backend process exited early." >&2
fi
if ! kill -0 "${FRONTEND_PID}" 2>/dev/null; then
  echo "[Error] Frontend process exited early." >&2
fi
exit 1

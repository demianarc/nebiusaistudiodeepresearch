#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
demo_root="$PWD"

if [[ ! -x backend/venv/bin/python || ! -f frontend/.next/BUILD_ID ]]; then
  echo "Install dependencies and build the UI first; see LOCAL_SETUP.md."
  exit 1
fi

backend/venv/bin/python - <<'PY'
import socket
for port in (8000, 3004):
    with socket.socket() as sock:
        try:
            sock.bind(('127.0.0.1', port))
        except OSError:
            raise SystemExit(f'Port {port} is already in use. Stop the existing demo before restarting.')
PY

mkdir -p backend/logs
(cd backend && exec ./venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000 --env-file .env) > backend/logs/local-backend.log 2>&1 &
demo_backend_pid=$!
(cd frontend && exec node node_modules/next/dist/bin/next start --hostname 127.0.0.1 --port 3004) > backend/logs/local-frontend.log 2>&1 &
demo_frontend_pid=$!

cleanup() {
  kill "$demo_backend_pid" "$demo_frontend_pid" 2>/dev/null || true
  wait "$demo_backend_pid" "$demo_frontend_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 0' INT TERM

echo "Starting Nebius × Tavily at http://localhost:3004"
echo "Logs: $demo_root/backend/logs/local-{backend,frontend}.log"
echo "Press Ctrl+C to stop both services."
while kill -0 "$demo_backend_pid" 2>/dev/null && kill -0 "$demo_frontend_pid" 2>/dev/null; do
  sleep 1
done
echo "A demo service stopped. Check the logs above."
exit 1

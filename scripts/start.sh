#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
mkdir -p logs
export PYTHONPATH="$ROOT/shared"

start() {
  local name=$1 port=$2
  (cd "$name" && SERVICE_NAME=$name PYTHONPATH="$ROOT/shared:$ROOT/harness" \
    .venv/bin/uvicorn main:app --host 127.0.0.1 --port "$port" >"$ROOT/logs/$name.log" 2>&1 &)
  echo "$name on 127.0.0.1:$port"
}

docker compose up -d db redis mailpit
start mystery 8301
start kitchen 8302
start quiz 8303
start gateway 8300
(cd web && GATEWAY_URL=http://127.0.0.1:8300 npm run dev >"$ROOT/logs/web.log" 2>&1 &)
echo "web on http://localhost:3100   mail on http://localhost:8025"
echo "Stop with scripts/stop.sh"

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ needed"'

for service in gateway mystery kitchen quiz; do
  echo "== $service: own virtual environment =="
  python3 -m venv "$service/.venv"
  "$service/.venv/bin/pip" install --upgrade pip
  "$service/.venv/bin/pip" install -r "$service/requirements.txt"
done

echo "== web =="
(cd web && npm install)

[ -f .env ] || { cp .env.example .env; echo "Created .env from .env.example. Fill it in."; }
docker compose up -d db redis mailpit
echo "Setup done. Next: scripts/start.sh"

#!/usr/bin/env bash
cd "$(dirname "$0")/.."
pkill -f "uvicorn main:app --host 127.0.0.1 --port 830" || true
pkill -f "nuxt dev --port 3100" || true
docker compose stop db redis mailpit

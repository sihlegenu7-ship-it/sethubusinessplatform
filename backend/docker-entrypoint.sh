#!/bin/sh
# Starts the API. Any arguments run instead (e.g. `alembic upgrade head` for a one-off migration).
set -eu

if [ "$#" -gt 0 ]; then
  exec "$@"
fi

# Run migrations here only when this container is the sole writer (single instance).
# Docker Compose sets RUN_MIGRATIONS=false and uses a one-off migrate service instead.
if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  alembic upgrade head
fi

# One worker: SQLite has a single writer and startup seeding should run once.
exec uvicorn backend.main:app --app-dir src \
  --host 0.0.0.0 --port "${PORT:-8002}" \
  --proxy-headers --forwarded-allow-ips "${FORWARDED_ALLOW_IPS:-127.0.0.1}"

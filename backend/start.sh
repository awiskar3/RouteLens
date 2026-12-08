#!/usr/bin/env sh
set -eu

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  if ! alembic -c alembic.ini upgrade head; then
    if [ "${DEMO_MODE:-true}" != "true" ]; then
      echo "Database migration failed while demo mode is disabled." >&2
      exit 1
    fi
    echo "Database unavailable; continuing in explicit demo mode." >&2
  fi
fi
exec uvicorn app.main:app --host 0.0.0.0 --port 8000

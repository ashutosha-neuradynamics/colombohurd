#!/bin/bash
set -e

if [ -n "$DATABASE_URL" ] && [[ "$DATABASE_URL" == *"db"* ]]; then
    echo "Waiting for database..."
    while ! pg_isready -h db -U colombohurd 2>/dev/null; do
        sleep 1
    done
fi

echo "Running migrations..."
alembic upgrade head || echo "Migration failed or already applied"

echo "Starting application..."
exec "$@"


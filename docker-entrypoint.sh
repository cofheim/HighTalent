#!/bin/sh
set -e

# Wait for the database to be ready
echo "Waiting for postgres..."
while ! PGPASSWORD=$DB_PASS psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -c '\q' > /dev/null 2>&1; do
  echo "Postgres is unavailable - sleeping"
  sleep 1
done
echo "Postgres is up - continuing..."

# Apply database migrations
echo "Applying database migrations..."
alembic upgrade head

# Start server
echo "Starting server on 0.0.0.0:8000"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000

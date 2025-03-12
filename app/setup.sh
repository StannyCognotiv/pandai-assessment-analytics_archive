#!/bin/sh

echo "Starting setup..."

echo "Waiting for database to be ready..."
until pg_isready -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER"; do
    echo "Database is unavailable - sleeping..."
    sleep 2
done

echo "Database is up - continuing..."

# Check if the Alembic migrations folder exists and has files
if [ ! -d "migrations/versions" ] || [ -z "$(ls -A migrations/versions)" ]; then
    echo "No migrations found. Generating initial migration..."
    alembic revision --autogenerate -m "Initial migration"
fi

# Apply database migrations
echo "Applying database migrations..."
alembic upgrade head

# Start the application
echo "Starting the application..."
exec python main.py  # 'exec' ensures it runs as PID 1 inside the container

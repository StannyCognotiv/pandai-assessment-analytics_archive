#!/bin/sh

echo "Starting setup..."

echo "Waiting for database to be ready..."
until pg_isready -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER"; do
    echo "Database is unavailable - sleeping..."
    sleep 2
done

echo "Database is up - continuing..."

# Apply database migrations
echo "Applying database migrations..."
alembic upgrade head

# Seed database
echo "Seeding database..."
python seed_data.py

# Start the application
echo "Starting the application..."
exec python main.py  # 'exec' ensures it runs as PID 1 inside the container

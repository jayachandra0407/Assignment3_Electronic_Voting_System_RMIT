#!/bin/sh

# Wait for MySQL to be ready before starting the backend
echo "⏳ Waiting for MySQL to start..."

until nc -z db 3306; do
  sleep 1
done

echo "✅ MySQL is up - starting FastAPI"
exec "$@"

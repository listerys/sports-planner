#!/bin/bash

wait_for_db() {
  echo "Waiting for database to be ready..."
  for i in 1 2 3 4 5 6 7 8 9 10; do
    python manage.py migrate --check >/dev/null 2>&1 && return 0
    echo "Attempt $i: DB not ready, retrying in 5s..."
    sleep 5
  done
  echo "DB still not ready, proceeding anyway..."
  return 0
}

wait_for_db

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser if it doesn't exist
echo "Creating superuser if needed..."
python manage.py shell -c "
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin/admin123')
else:
    print('Superuser already exists')
"

# Populate initial data
echo "Populating initial data..."
python manage.py populate_sports || true
python manage.py populate_transport_modes || true
python manage.py populate_achievements || true

# Start the application with ASGI (Django + FastAPI mounted)
echo "Starting ASGI application..."
exec uvicorn green_sports_planner.asgi:application --host 0.0.0.0 --port ${PORT:-8000}

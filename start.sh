#!/bin/bash

# Wait for database to be ready
echo "Waiting for database..."
sleep 5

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

# Start the application
echo "Starting application..."
exec gunicorn green_sports_planner.wsgi:application --bind 0.0.0.0:$PORT

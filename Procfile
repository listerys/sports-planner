web: gunicorn green_sports_planner.wsgi:application --bind 0.0.0.0:$PORT
api: uvicorn fastapi_service.main:app --host 0.0.0.0 --port $FASTAPI_PORT

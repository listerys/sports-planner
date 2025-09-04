# Green Sports Planner — Django + FastAPI

A web app for planning pickup sports with **weather-aware suggestions** and **carbon footprint** comparisons.

## What’s inside

- **Django** (auth, events, pages)
- **FastAPI** (weather, venues, travel & CO₂ math, suggestions)
- **Leaflet.js** maps
- Optional cron-friendly cache refresher

---

## Quickstart (local)

1) **Python env**  
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2) **Environment**  
Copy `env.example` → `.env` and fill in any API keys you have. You can run without keys (the FastAPI service will gracefully fall back to simple/approximate logic), but live data needs keys.

3) **Migrations & superuser**  
```bash
python manage.py migrate
python manage.py createsuperuser
```

4) **Run the servers** (two terminals or two processes):

- **Django** (web, http://127.0.0.1:8000):  
```bash
python manage.py runserver 0.0.0.0:8000
```
- **FastAPI** (backend, http://127.0.0.1:8001):  
```bash
uvicorn fastapi_service.main:app --reload --host 0.0.0.0 --port 8001
```

5) **Log in**  
Open http://127.0.0.1:8000 and sign up (or visit `/admin` for the admin).

---

## .env variables

```
# Django
SECRET_KEY=change-me
DEBUG=1
ALLOWED_HOSTS=127.0.0.1,localhost

# Cross-service
FASTAPI_BASE_URL=http://127.0.0.1:8001

# APIs (optional but recommended for best results)
FOURSQUARE_API_KEY=
ORS_API_KEY=              # OpenRouteService (distance/routing) alternative to Google
GOOGLE_MAPS_API_KEY=      # (Distance Matrix) leave empty if not using Google

# Overpass API URL (OpenStreetMap)
OVERPASS_URL=https://overpass-api.de/api/interpreter
```

---

## Features to try

- Create an event (e.g., “Soccer @ Central Park, Sat 3:00 PM”).
- On the event page:
  - See **weather**, **venue suggestions**, and **risk alerts**.
  - View an **interactive map** with nearby venues.
  - Click **Use my location** to compare travel modes and CO₂.
  - See **bar chart** comparing emissions per travel mode.

---

## Emission factors (kg CO₂ / km)

These are intentionally simple and can be updated in `fastapi_service/emissions.py`:
- car: 0.192
- motorcycle: 0.103
- bus/transit: 0.082
- train: 0.041
- bike/walk: 0

---

## Cron / cache refresh (optional)

There’s a sample management command:
```bash
python manage.py refresh_caches
```
Use `cron` or `systemd timers` to run it periodically.

---

## Notes

- Venues are pulled via OpenStreetMap Overpass or Foursquare (if key provided).
- Routing uses OpenRouteService if available, otherwise simple Haversine distance.
- Weather uses Open-Meteo API (free, no API key required); provides accurate current weather data.

---

## Recent Updates

### Dynamic Data Models
- **Sports**: Now fully configurable through Django admin (15 sports pre-loaded)
- **Transport Modes**: Emission factors and speeds are now database-driven
- **Events**: Cleaner model with venue-based locations only
- **Weather**: Enhanced to properly handle future event forecasts

### Key Features
- Real-time weather forecasts for event dates (up to 7 days)
- Dynamic venue suggestions based on sport and location
- Configurable transportation modes with emission tracking
- Interactive maps showing nearby venues
- Carbon footprint comparison charts

### Architecture
- Django handles authentication, events, and data management
- FastAPI provides weather, routing, and venue search APIs
- All previously hardcoded data (except venues) is now dynamic

Enjoy and go green! 🌱

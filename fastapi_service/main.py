from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import WeatherResponse, VenueResponse, TravelResponse, SuggestionResponse, EventIn
from .clients import get_weather, get_venues, route_and_emissions
from .suggestions import build_suggestion

app = FastAPI(title="Green Sports Planner API")

ALLOWED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://your-domain.com",  # Replace with your actual domain
    "https://www.your-domain.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

# Additional health endpoint for platform checks
@app.get("/healthz")
def healthz():
    return {"status": "healthy"}

@app.get("/weather/{lat_lon}/{iso}", response_model=WeatherResponse)
async def weather(lat_lon: str, iso: str):
    try:
        lat, lon = [float(x) for x in lat_lon.split(",")]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid coordinates")
    data = await get_weather(lat, lon, iso)
    return data

@app.get("/venues/{lat_lon}/{sport}", response_model=VenueResponse)
async def venues(lat_lon: str, sport: str):
    try:
        lat, lon = [float(x) for x in lat_lon.split(",")]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid coordinates")
    vs = await get_venues(lat, lon, sport)
    return {"venues": vs}

@app.get("/travel/{start}/{end}/{mode}", response_model=TravelResponse)
async def travel(start: str, end: str, mode: str):
    try:
        slat, slon = [float(x) for x in start.split(",")]
        elat, elon = [float(x) for x in end.split(",")]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid coordinates")
    r = await route_and_emissions(slat, slon, elat, elon, mode)
    r['mode'] = mode
    return r

@app.post("/suggestions", response_model=SuggestionResponse)
async def suggestions(ev: EventIn):
    w = await get_weather(ev.lat, ev.lon, ev.datetime)
    vs = await get_venues(ev.lat, ev.lon, ev.sport)
    message = build_suggestion(ev.model_dump(), w, vs)
    return {"message": message}

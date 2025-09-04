from pydantic import BaseModel, Field
from typing import List, Optional

class WeatherResponse(BaseModel):
    summary: str
    temp_c: float
    precip_mm: float
    risk_level: str
    alert: Optional[str] = None

class Venue(BaseModel):
    name: str
    lat: float
    lon: float
    is_indoor: bool = False

class VenueResponse(BaseModel):
    venues: List[Venue]

class TravelResponse(BaseModel):
    distance_km: float
    duration_min: float
    co2_kg: float
    mode: str

class EventIn(BaseModel):
    sport: str
    datetime: str
    lat: float
    lon: float
    is_indoor: bool = False

class SuggestionResponse(BaseModel):
    message: str

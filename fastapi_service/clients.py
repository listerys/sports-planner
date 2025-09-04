import math
import httpx
from datetime import datetime
from typing import List, Dict, Any, Optional
from .settings import FOURSQUARE_API_KEY, OVERPASS_URL, GOOGLE_MAPS_API_KEY, ORS_API_KEY
from .emissions import EMISSION_FACTORS, DEFAULT_SPEED_KMH

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dl/2)**2
    return 2*R*math.atan2(math.sqrt(a), math.sqrt(1-a))

async def get_weather(lat: float, lon: float, iso_dt: str) -> Dict[str, Any]:
    # Use Open-Meteo API (free, no API key required)
    try:
        from datetime import datetime, timedelta
        import pytz
        
        # Parse the event datetime - handle various formats
        try:
            # Clean up the datetime string
            clean_dt = iso_dt.replace('\\u002D', '-').replace('\\u002B', '+').replace('\\u003A', ':')
            if clean_dt.endswith('Z'):
                clean_dt = clean_dt.replace('Z', '+00:00')
            elif '+' not in clean_dt and '-' in clean_dt and clean_dt.count('-') >= 3:
                # If no timezone info, assume UTC
                clean_dt = clean_dt + '+00:00'
            
            event_dt = datetime.fromisoformat(clean_dt)
            # Ensure both datetimes are timezone-aware
            if event_dt.tzinfo is None:
                event_dt = pytz.UTC.localize(event_dt)
            now = datetime.now(pytz.UTC)
        except Exception as parse_error:
            # Fallback to current time if parsing fails
            print(f"DateTime parsing error: {parse_error}, input: {iso_dt}")
            event_dt = datetime.now(pytz.UTC)
            now = event_dt
        
        async with httpx.AsyncClient(timeout=8) as client:
            # Open-Meteo provides current weather and hourly forecasts
            url = "https://api.open-meteo.com/v1/forecast"
            
            # Calculate days ahead for forecast - ensure both are timezone-aware
            try:
                days_ahead = max(1, min(7, (event_dt - now).days + 1))
            except TypeError:
                # Fallback if timezone comparison fails
                days_ahead = 1
            
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,precipitation,weather_code",
                "hourly": "temperature_2m,precipitation,weather_code",
                "timezone": "auto",
                "forecast_days": days_ahead
            }
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()
            
            # Determine whether to use current or forecast data
            try:
                time_diff = (event_dt - now).total_seconds()
                use_current = time_diff < 3600  # Within 1 hour, use current
            except TypeError:
                # Fallback if timezone comparison fails
                use_current = False
                time_diff = 0
            
            if use_current:  # Within 1 hour, use current
                current = data.get('current', {})
                temp_c = float(current.get('temperature_2m', 22.0))
                precip = float(current.get('precipitation', 0.0))
                weather_code = current.get('weather_code', 0)
            else:
                # Use hourly forecast data
                hourly = data.get('hourly', {})
                times = hourly.get('time', [])
                temps = hourly.get('temperature_2m', [])
                precips = hourly.get('precipitation', [])
                codes = hourly.get('weather_code', [])
                
                # Find the closest forecast hour
                target_hour = None
                for i, time_str in enumerate(times):
                    forecast_time = datetime.fromisoformat(time_str)
                    # Ensure forecast time is timezone-aware
                    if forecast_time.tzinfo is None:
                        forecast_time = pytz.UTC.localize(forecast_time)
                    if forecast_time >= event_dt:
                        target_hour = i
                        break
                
                if target_hour is not None and target_hour < len(temps):
                    temp_c = float(temps[target_hour])
                    precip = float(precips[target_hour])
                    weather_code = codes[target_hour] if target_hour < len(codes) else 0
                else:
                    # Fallback to last available data
                    temp_c = float(temps[-1]) if temps else 22.0
                    precip = float(precips[-1]) if precips else 0.0
                    weather_code = codes[-1] if codes else 0
            
            # Map weather code to description
            desc = get_weather_description(weather_code)
            
            # Determine risk level
            risk = "low"
            alert = None
            if precip >= 0.5:
                risk = "high"
                alert = "Rain expected—consider indoor venue or later time."
            elif temp_c >= 33 or temp_c <= -5:
                risk = "medium"
                alert = "Extreme temperature—ensure hydration/indoor option."
            try:
                if (event_dt - now).days > 5:
                    alert = "Long-range forecast may change"
            except TypeError:
                # Skip alert if timezone comparison fails
                pass
            
            return {"summary": desc, "temp_c": temp_c, "precip_mm": precip, "risk_level": risk, "alert": alert}
    except Exception as e:
        return {"summary": "Unknown", "temp_c": 0.0, "precip_mm": 0.0, "risk_level": "unknown", "alert": f"Weather unavailable: {str(e)}"}

def get_weather_description(code: int) -> str:
    """Convert Open-Meteo weather codes to human-readable descriptions"""
    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow fall",
        73: "Moderate snow fall",
        75: "Heavy snow fall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }
    return weather_codes.get(code, "Fair")

async def get_venues(lat: float, lon: float, sport: str) -> List[Dict[str, Any]]:
    # Attempt Overpass (OpenStreetMap) query for sport facilities
    query_map = {
        "soccer": "soccer",
        "basketball": "basketball",
        "tennis": "tennis",
        "running": "athletics"
    }
    key = query_map.get(sport, "sports_centre")
    try:
        q = f'''
        [out:json][timeout:15];
        (
          node["sport"="{key}"](around:3000,{lat},{lon});
          way["sport"="{key}"](around:3000,{lat},{lon});
          relation["sport"="{key}"](around:3000,{lat},{lon});
        );
        out center 20;
        '''
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(OVERPASS_URL, data={"data": q})
            r.raise_for_status()
            j = r.json()
        venues = []
        for el in j.get("elements", [])[:20]:
            tags = el.get("tags", {})
            name = tags.get("name") or tags.get("leisure") or key.title()
            is_indoor = tags.get("indoor") == "yes"
            if "center" in el:
                vlat, vlon = el["center"]["lat"], el["center"]["lon"]
            else:
                vlat, vlon = el.get("lat"), el.get("lon")
            if vlat is None or vlon is None:
                continue
            venues.append({"name": name, "lat": vlat, "lon": vlon, "is_indoor": is_indoor})
        if not venues:
            # fallback: just suggest the event location as a "venue"
            venues = [{"name": "Event location", "lat": lat, "lon": lon, "is_indoor": False}]
        return venues
    except Exception:
        return [{"name": "Event location", "lat": lat, "lon": lon, "is_indoor": False}]

async def route_and_emissions(lat1: float, lon1: float, lat2: float, lon2: float, mode: str) -> Dict[str, float]:
    mode = mode.lower()
    if ORS_API_KEY:
        try:
            profile = {"walk":"foot-walking","bike":"cycling-regular","car":"driving-car",
                       "transit":"driving-car","train":"driving-car"}.get(mode, "driving-car")
            async with httpx.AsyncClient(timeout=12) as client:
                url = f"https://api.openrouteservice.org/v2/directions/{profile}"
                params = {"api_key": ORS_API_KEY, "start": f"{lon1},{lat1}", "end": f"{lon2},{lat2}"}
                r = await client.get(url, params=params)
                r.raise_for_status()
                data = r.json()
                s = data["features"][0]["properties"]["segments"][0]
                distance_km = s["distance"]/1000.0
                duration_min = s["duration"]/60.0
        except Exception:
            distance_km = haversine_km(lat1, lon1, lat2, lon2)
            duration_min = max(distance_km / max(5, DEFAULT_SPEED_KMH.get(mode, 30)) * 60, 1)
    else:
        distance_km = haversine_km(lat1, lon1, lat2, lon2)
        duration_min = max(distance_km / max(5, DEFAULT_SPEED_KMH.get(mode, 30)) * 60, 1)

    factor = EMISSION_FACTORS.get(mode, EMISSION_FACTORS["car"])
    co2_kg = distance_km * factor
    return {"distance_km": distance_km, "duration_min": duration_min, "co2_kg": co2_kg}

"""Deterministic Open-Meteo responses for automated dashboard tests."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.integrations import weather

PLACES = (
    {"name": "Amsterdam", "latitude": 52.37, "longitude": 4.89},
    {"name": "Eindhoven", "latitude": 51.45, "longitude": 5.47},
)


def request(url, params):
    if url == "https://geocoding-api.open-meteo.com/v1/search":
        query = params["name"].casefold()
        if query == "onbekende testplaats":
            raise TimeoutError("Simulated geocoding outage")
        return {
            "results": [place for place in PLACES if place["name"].casefold().startswith(query)]
        }
    if url != "https://api.open-meteo.com/v1/forecast":
        raise AssertionError("Unexpected weather provider URL")
    zone = ZoneInfo(params["timezone"])
    now = datetime.now(zone).replace(minute=0, second=0, microsecond=0)
    timestamp = int(now.timestamp())
    days = [
        int(datetime.combine(now.date() + timedelta(days=index), time.min, zone).timestamp())
        for index in range(5)
    ]
    return {
        "current": {
            "time": timestamp,
            "temperature_2m": 0,
            "apparent_temperature": -2,
            "weather_code": 2,
            "is_day": 1,
            "wind_speed_10m": 12,
            "wind_direction_10m": 270,
        },
        "hourly": {
            "time": [timestamp + index * 3600 for index in range(12)],
            "temperature_2m": list(range(12)),
            "weather_code": [2] * 12,
            "is_day": [1] * 12,
            "precipitation_probability": [None] + [10] * 11,
        },
        "daily": {
            "time": days,
            "temperature_2m_min": [-2] * 5,
            "temperature_2m_max": [4, 5, 6, 7, 8],
            "weather_code": [2, 3, 61, 2, 0],
            "precipitation_probability_max": [10, 20, 70, 10, 0],
        },
    }


def install():
    weather.request = request

"""Open-Meteo location lookup and shared forecast cache."""

import json
from datetime import datetime, timezone
from math import isfinite
from threading import Lock
from time import monotonic
from urllib.parse import urlencode
from urllib.request import urlopen

from ..db import settings
from ..errors import DomainError
from .common import log_failure

CURRENT = (
    "temperature_2m,apparent_temperature,weather_code,is_day,wind_speed_10m,wind_direction_10m"
)
HOURLY = "temperature_2m,weather_code,is_day,precipitation_probability"
DAILY = "temperature_2m_min,temperature_2m_max,weather_code,precipitation_probability_max"
MAX_STALE_SECONDS = 3 * 3600
UPSTREAM_ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError)

# Approximate city centres for forecasts when geocoding is unavailable.
DUTCH_CITY_CENTRES = (
    ("Alkmaar", 52.63, 4.75),
    ("Almere", 52.35, 5.26),
    ("Amersfoort", 52.16, 5.39),
    ("Amsterdam", 52.37, 4.89),
    ("Apeldoorn", 52.21, 5.97),
    ("Arnhem", 51.98, 5.91),
    ("Assen", 53.00, 6.56),
    ("Breda", 51.59, 4.78),
    ("Den Bosch", 51.69, 5.30),
    ("Den Haag", 52.08, 4.31),
    ("Eindhoven", 51.45, 5.47),
    ("Enschede", 52.22, 6.90),
    ("Groningen", 53.22, 6.57),
    ("Haarlem", 52.39, 4.65),
    ("Leeuwarden", 53.20, 5.80),
    ("Leiden", 52.16, 4.49),
    ("Lelystad", 52.51, 5.48),
    ("Maastricht", 50.85, 5.69),
    ("Middelburg", 51.50, 3.61),
    ("Nijmegen", 51.84, 5.86),
    ("Rotterdam", 51.92, 4.48),
    ("Tilburg", 51.56, 5.09),
    ("Utrecht", 52.09, 5.12),
    ("Zwolle", 52.51, 6.09),
)


def location(value):
    if type(value) is not dict:
        raise DomainError(422, "Kies een geldige weerlocatie.")
    name = value.get("name")
    latitude = value.get("latitude")
    longitude = value.get("longitude")
    if (
        not isinstance(name, str)
        or not 1 <= len(name.strip()) <= 160
        or type(latitude) not in (int, float)
        or type(longitude) not in (int, float)
        or not -90 <= latitude <= 90
        or not -180 <= longitude <= 180
    ):
        raise DomainError(422, "Kies een geldige weerlocatie.")
    return {"name": name.strip(), "latitude": latitude, "longitude": longitude}


def request(url, params):
    # urllib uses the proxy for HTTPS without initializing unrelated proxy transports.
    with urlopen(f"{url}?{urlencode(params)}", timeout=5) as response:
        return json.load(response)


def search(query):
    try:
        results = request(
            "https://geocoding-api.open-meteo.com/v1/search",
            {"name": query, "language": "nl", "count": 8},
        ).get("results", [])
        return [
            location(
                {
                    **result,
                    "name": ", ".join(
                        dict.fromkeys(
                            result[key] for key in ("name", "admin1", "country") if result.get(key)
                        )
                    ),
                }
            )
            for result in results
        ]
    except (*UPSTREAM_ERRORS, DomainError) as error:
        log_failure("Weather location search", error)
        prefix = query.strip().casefold()
        matches = [
            {"name": name, "latitude": latitude, "longitude": longitude, "source": "local"}
            for name, latitude, longitude in DUTCH_CITY_CENTRES
            if name.casefold().startswith(prefix)
        ]
        if matches:
            return matches[:8]
        raise DomainError(
            502, "Plaats niet gevonden in de lokale lijst. Voer de coördinaten handmatig in."
        )


def number(value):
    return value if type(value) in (float, int) and isfinite(value) else None


def rows(series, fields):
    return [
        dict(zip(("time", *fields.split(",")), (number(value) for value in row), strict=True))
        for row in zip(series["time"], *(series[field] for field in fields.split(",")), strict=True)
    ]


def forecast(place, zone):
    data = request(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "timezone": zone,
            "timeformat": "unixtime",
            "current": CURRENT,
            "hourly": HOURLY,
            "daily": DAILY,
            "forecast_days": 5,
        },
    )
    current = {key: number(data["current"][key]) for key in CURRENT.split(",")}
    hourly = rows(data["hourly"], HOURLY)
    daily = rows(data["daily"], DAILY)
    if current["temperature_2m"] is None or any(item["time"] is None for item in hourly + daily):
        raise ValueError("Invalid forecast")
    return {
        "current": current,
        "hourly": [item for item in hourly if item["time"] >= data["current"]["time"]][:12],
        "daily": daily,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


class Weather:
    def __init__(self, database):
        self.database = database
        self.lock = Lock()
        self.key = None
        self.data = None
        self.retry_at = 0
        self.stale = False
        self.fetched_at = 0
        self.last_success = None

    def refresh(self):
        with self.lock:
            self.retry_at = 0
        return self.get()

    def configuration(self):
        with self.database.connect() as db:
            cfg = settings(db)
        return cfg["weather_enabled"], cfg["weather_location"], cfg["timezone"]

    def get(self):
        with self.lock:
            enabled, place, zone = self.configuration()
            key = (place, zone) if enabled and place else None
            if key != self.key:
                self.key, self.data, self.retry_at, self.stale = key, None, 0, False
                self.last_success = None
            if key is None:
                return {"enabled": False}
            if monotonic() >= self.retry_at:
                try:
                    data = forecast(place, zone)
                except UPSTREAM_ERRORS as error:
                    log_failure("Weather forecast", error)
                    self.stale = True
                    self.retry_at = monotonic() + 60
                else:
                    self.data = data
                    self.fetched_at = monotonic()
                    self.last_success = data["updated_at"]
                    self.stale = False
                    self.retry_at = monotonic() + 900
                if self.configuration() != (enabled, place, zone):
                    return {"enabled": False}
            if self.data and monotonic() - self.fetched_at > MAX_STALE_SECONDS:
                self.data = None
            return {
                "enabled": True,
                "last_success": self.last_success,
                "place": place["name"],
                "timezone": zone,
                "forecast": self.data,
                "stale": self.stale,
            }

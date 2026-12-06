"""Weather settings, provider mapping and stale fallback via the real API."""

from fastapi.testclient import TestClient

from app.application import create_app
from app.config import AppConfig
from app.integrations import weather


def test_weather_location_cache_and_stale_fallback(tmp_path, monkeypatch):
    clock = 0
    outage = False
    forecast_requests = []
    place = {"name": "Amsterdam", "latitude": 52.37, "longitude": 4.89}
    epoch = 1_798_000_000

    def request(url, params):
        if "geocoding" in url:
            if params["name"] != "Amsterdam":
                raise TimeoutError("fictitious geocoding outage")
            assert params["name"] == "Amsterdam"
            return {"results": [place]}
        forecast_requests.append(params)
        if outage:
            raise TimeoutError("fictitious outage")
        current = dict.fromkeys(weather.CURRENT.split(","), 0)
        hourly = {field: [0] * 13 for field in weather.HOURLY.split(",")}
        hourly["precipitation_probability"][0] = None
        return {
            "current": {**current, "time": epoch},
            "hourly": {**hourly, "time": [epoch + i * 3600 for i in range(13)]},
            "daily": {"time": [epoch], **{field: [0] for field in weather.DAILY.split(",")}},
        }

    monkeypatch.setattr(weather, "request", request)
    monkeypatch.setattr(weather, "monotonic", lambda: clock)
    app = create_app(
        AppConfig(tmp_path / "data", tmp_path / "cache", "test-password", background_enabled=False)
    )
    with TestClient(app, headers={"X-Family-Request": "1"}) as client:
        assert client.get("/api/weather").json() == {"enabled": False}
        lookup = "/api/admin/weather/locations?query=Amsterdam"
        assert client.get(lookup).status_code == 401
        assert client.post("/api/login", json={"password": "test-password"}).status_code == 200
        assert client.get(lookup).json() == [place]
        offline_lookup = "/api/admin/weather/locations"
        assert client.get(offline_lookup, params={"query": "eindhoven"}).json() == [
            {"name": "Eindhoven", "latitude": 51.45, "longitude": 5.47, "source": "local"}
        ]
        assert (
            client.get(offline_lookup, params={"query": "onbekende testplaats"}).status_code == 502
        )
        url = "/api/admin/settings"
        cfg = client.get(url).json() | {"weather_enabled": True}
        assert cfg["weather_location"] == place
        assert client.post(url, json=cfg | {"weather_location": None}).status_code == 422
        assert client.post(url, json=cfg | {"weather_location": place}).status_code == 200
        first = client.get("/api/weather").json()
        assert first["forecast"]["current"]["temperature_2m"] == 0
        assert len(first["forecast"]["hourly"]) == 12
        assert first["forecast"]["hourly"][0]["precipitation_probability"] is None
        assert client.get("/api/weather").json() == first
        assert len(forecast_requests) == 1

        clock = 900
        outage = True
        stale = client.get("/api/weather").json()
        assert stale == first | {"stale": True}
        assert client.get("/api/weather").json() == stale
        assert len(forecast_requests) == 2

        cfg = client.get(url).json()
        new_place = place | {"name": "Utrecht", "latitude": 52.09}
        assert client.post(url, json=cfg | {"weather_location": new_place}).status_code == 200
        result = client.get("/api/weather").json()
        assert result["place"] == "Utrecht"
        assert result["forecast"] is None
        assert forecast_requests[-1]["latitude"] == 52.09


def test_weather_expires_and_recovers(tmp_path, monkeypatch):
    """WEER-02: stale forecasts expire even when upstream remains unavailable."""
    from app.db import Database

    clock = 0
    outage = False
    database = Database(tmp_path)
    database.init()
    service = weather.Weather(database)
    monkeypatch.setattr(service, "configuration", lambda: (True, {"name": "Delft"}, "UTC"))
    monkeypatch.setattr(weather, "monotonic", lambda: clock)

    def fetch(*args):
        if outage:
            raise TimeoutError("secret upstream details")
        return {"current": {"temperature_2m": 7}, "updated_at": "2026-12-06T12:00:00Z"}

    monkeypatch.setattr(weather, "forecast", fetch)
    first = service.get()
    outage = True
    clock = 901
    assert service.get()["forecast"] == first["forecast"]
    clock = 3 * 3600 + 1
    expired = service.get()
    assert expired["forecast"] is None
    assert expired["last_success"] == first["forecast"]["updated_at"]
    outage = False
    clock += 61
    assert service.get()["forecast"] == first["forecast"]
    assert service.get()["stale"] is False


def test_weather_refresh_requires_admin(tmp_path):
    config = AppConfig(
        tmp_path / "data", tmp_path / "cache", "test-password", background_enabled=False
    )
    with TestClient(create_app(config), headers={"X-Family-Request": "1"}) as client:
        assert client.post("/api/admin/weather/refresh").status_code == 401
        assert client.post("/api/login", json={"password": "test-password"}).status_code == 200
        assert client.post("/api/admin/weather/refresh").json() == {"enabled": False}

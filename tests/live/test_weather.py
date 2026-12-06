"""WEER-01/02 through the real browser, HTTP adapter and Open-Meteo."""

import math
from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from playwright.sync_api import expect


def test_live_weather_on_two_screens(live_page, live_app, browser, weather_gate):
    page = live_page
    api, _, _ = live_app
    page.set_viewport_size({"width": 390, "height": 664})
    page.get_by_label("Weer naast de klok tonen").check()
    page.get_by_label("Plaatsnaam", exact=True).fill("Delft")
    with page.expect_response("**/api/admin/weather/locations?*") as lookup:
        page.get_by_role("button", name="Plaats zoeken").click()
    assert lookup.value.ok, "Live location provider unavailable"
    places = lookup.value.json()
    place = next(
        p
        for p in places
        if p["name"].split(",")[0] == "Delft"
        and 51.95 < p["latitude"] < 52.08
        and 4.28 < p["longitude"] < 4.45
    )
    assert place.get("source") != "local", "Live test received local fallback"
    page.get_by_label("Zoekresultaten").select_option(label=place["name"])
    page.get_by_role("button", name="Instellingen opslaan").click()
    expect(page.locator("#toast")).to_have_text("Opgeslagen")
    page.get_by_role("button", name="Sluiten", exact=True).click()
    expect(page.locator("#weather-toggle")).to_be_visible()
    page.locator("#weather-toggle").click()
    expect(page.locator("#weather-dialog")).to_be_visible()
    payload = api.get("/api/weather").json()
    assert not payload["stale"] and payload["forecast"], "Live forecast unavailable"
    forecast = payload["forecast"]
    assert math.isfinite(forecast["current"]["temperature_2m"])
    now = datetime.now(ZoneInfo(payload["timezone"]))
    hours = [row["time"] for row in forecast["hourly"]]
    assert len(hours) == 12 and abs(hours[0] - now.timestamp()) < 7200
    assert all(b - a == 3600 for a, b in zip(hours, hours[1:]))
    assert [
        datetime.fromtimestamp(row["time"], now.tzinfo).date() for row in forecast["daily"]
    ] == [now.date() + timedelta(days=i) for i in range(5)]
    expect(page.locator(".weather-hours li")).to_have_count(12)
    expect(page.locator(".weather-days li")).to_have_count(5)
    summary = page.locator("#weather-summary").inner_text()
    with browser.new_context() as context:
        second = context.new_page()
        second.goto(str(api.base_url))
        expect(second.locator("#weather-summary")).to_have_text(summary)
        assert second.request.get(str(api.base_url) + "/api/weather").json() == payload
        second.reload()
        expect(second.locator("#weather-summary")).to_have_text(summary)

    weather_gate.blocked.set()
    fallback = api.get("/api/admin/weather/locations", params={"query": "Eindhoven"})
    assert fallback.is_success and fallback.json()[0]["source"] == "local"
    assert api.get("/api/admin/weather/locations", params={"query": "Delft"}).status_code == 502
    assert api.post(
        "/api/entities/groceries",
        json={
            "request_id": str(uuid4()),
            "id": str(uuid4()),
            "version": 0,
            "body": {"name": "Boodschap tijdens weeruitval"},
        },
    ).is_success
    assert any(
        g["name"] == "Boodschap tijdens weeruitval"
        for g in api.get("/api/state").json()["groceries"]
    )
    stale = api.post("/api/admin/weather/refresh").json()
    assert stale["stale"] and stale["forecast"] == forecast
    assert stale["last_success"] == forecast["updated_at"]
    page.reload()
    page.locator("#weather-toggle").click()
    expect(page.locator("#weather-dialog")).to_contain_text("laatst opgehaalde verwachting")
    weather_gate.blocked.clear()
    recovered = api.post("/api/admin/weather/refresh").json()
    assert recovered["forecast"] and not recovered["stale"]
    # A cold location has no previous data to display during an outage.
    cfg = api.get("/api/admin/settings").json()
    cfg["weather_location"] = {"name": "Utrecht", "latitude": 52.09, "longitude": 5.12}
    weather_gate.blocked.set()
    assert api.post("/api/admin/settings", json=cfg).is_success
    cold = api.get("/api/weather").json()
    assert cold["stale"] and cold["forecast"] is None
    weather_gate.blocked.clear()
    assert api.post("/api/admin/weather/refresh").json()["forecast"]

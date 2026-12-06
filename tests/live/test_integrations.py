"""Read genuine upstream data via the local app; credentials stay in a private file."""

import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import caldav
import pytest
from gameplay import finish_memory
from playwright.sync_api import expect


@pytest.fixture
def connected(live_app, integration_settings, request):
    if request.config.getoption("--live-scope") != "all":
        pytest.skip("Explicit weather-only run")
    api, _, _ = live_app
    supplied = integration_settings
    required = ("caldav", "immich_url", "immich_key", "albums", "ha_url", "ha_dashboard")
    missing = [key for key in required if not supplied.get(key)]
    if missing:
        pytest.fail("Live acceptance incomplete. Supply test settings for " + ", ".join(missing))
    cfg = api.get("/api/admin/settings").json()
    assert api.post("/api/admin/settings", json=cfg | supplied).is_success
    assert api.post("/api/admin/sync").is_success
    return api


def test_caldav_discovery_and_events(connected, integration_settings, live_app, source_settings):
    api = connected
    for account in integration_settings["caldav"]:
        response = api.post("/api/admin/discover/caldav", json=account)
        assert response.is_success and response.json(), "CalDAV discovery failed"
    state = api.get("/api/state").json()
    statuses = [value for key, value in state["status"].items() if key.startswith("caldav:")]
    assert statuses and all(status["ok"] for status in statuses), "CalDAV sync failed"
    assert state["events"], "Create an appointment in a selected real test calendar"
    _, _, restart = live_app
    # Compare real source mutations after actual application restarts.
    account = source_settings["caldav"][0]
    url = account["calendars"][0]["url"]
    with caldav.DAVClient(
        url=account["url"], username=account["username"], password=account["password"]
    ) as client:
        calendar = client.calendar(url=url)
        uid = str(uuid4())
        now = datetime.now(timezone.utc)
        title = "Acceptatie " + uid
        event = calendar.save_event(
            f"BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Samen//Live//NL\nBEGIN:VEVENT\nUID:{uid}\nDTSTART:{now:%Y%m%dT%H%M%SZ}\nDTEND:{now + timedelta(hours=1):%Y%m%dT%H%M%SZ}\nSUMMARY:{title}\nEND:VEVENT\nEND:VCALENDAR"
        )

        def visible(expected):
            restart()
            for _ in range(100):
                events = api.get("/api/state").json()["events"]
                found = [e for e in events if uid in e["id"]]
                if (found[0]["title"] if found else None) == expected:
                    return
                time.sleep(0.2)
            pytest.fail("CalDAV source change was not reflected after restart")

        try:
            visible(title)
            event.data = event.data.replace(title, title + " gewijzigd")
            event.save()
            visible(title + " gewijzigd")
        finally:
            event.delete()
        visible(None)


def test_immich_photo_and_memory(connected):
    from uuid import uuid4

    api = connected
    discovered = api.post("/api/admin/discover/immich", json={})
    assert discovered.is_success and discovered.json(), "Immich discovery failed"
    state = api.get("/api/state").json()
    assert len(state["photos"]) >= 6, "Select a real test album with at least six photos"
    for photo in state["photos"][:6]:
        response = api.get("/api/photos/" + photo["id"])
        assert response.is_success and response.content, "Immich image download failed"
        assert response.headers["content-type"].startswith("image/")
    member = str(uuid4())
    assert api.post(
        "/api/entities/members",
        json={
            "request_id": str(uuid4()),
            "id": member,
            "version": 0,
            "body": {"name": "Live acceptatie", "color": "#aa7755"},
        },
    ).is_success
    assert api.post(
        "/api/admin/points/adjustments",
        json={
            "request_id": str(uuid4()),
            "member_id": member,
            "amount": 100,
        },
    ).is_success
    game = next(g for g in state["games"] if g["id"] == "memory")
    bought = api.post(
        "/api/games/memory/sessions",
        json={
            "request_id": str(uuid4()),
            "member_id": member,
            "price": game["price"],
            "version": game["version"],
        },
    )
    assert bought.is_success and bought.json()["status"] == "active"
    finish_memory(api, bought.json())
    cfg = api.get("/api/admin/settings").json()
    cfg["albums"] = []
    assert api.post("/api/admin/settings", json=cfg).is_success
    assert api.get("/api/state").json()["photos"] == []
    assert api.get("/api/photos/" + state["photos"][0]["id"]).status_code == 404


def test_home_assistant_browser(connected, page, integration_settings):
    # The browser must reach HA. API reachability alone cannot validate cookies/frames.
    storage = integration_settings.get("ha_browser_state")
    if not storage:
        pytest.fail("Supply ha_browser_state from a test-user browser login")
    with page.context.browser.new_context(storage_state=storage) as context:
        view = context.new_page()
        view.goto(str(connected.base_url))
        view.get_by_role("tab", name="Home Assistant", exact=True).click()
        frame = view.locator("#ha-dashboard")
        expect(frame).to_be_visible()
        expect(view.frame_locator("#ha-dashboard").locator("home-assistant")).to_be_visible(
            timeout=30000
        )
        original = frame.element_handle()
        view.get_by_role("tab", name="Immich", exact=True).click()
        view.get_by_role("tab", name="Home Assistant", exact=True).click()
        assert original.evaluate("el => el.isConnected")

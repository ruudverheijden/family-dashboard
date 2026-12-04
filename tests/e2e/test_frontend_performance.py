"""PERF-02/03: bounded formatting work and stable integration elements."""

import pytest
from playwright.sync_api import expect


def module_base(page):
    return page.locator('script[type="module"]').get_attribute("src").rsplit("/", 1)[0] + "/js/"


def test_week_reuses_formatters_and_preserves_timezone_boundaries(dashboard):
    page = dashboard
    result = page.evaluate(
        """async (base) => {
          const {state} = await import(base + 'state.js');
          const {agendaView, eventsFor} = await import(base + 'calendar.js');
          state.day = '2026-03-23'; state.view = 'week';
          state.data.events = Array.from({length: 100}, (_, i) => ({
            id: String(i), title: 'Afspraak ' + i,
            start: '2026-03-29T00:30:00Z', end: '2026-03-29T01:30:00Z'
          }));
          const Native = Intl.DateTimeFormat;
          let constructions = 0;
          Intl.DateTimeFormat = function(...args) {
            constructions++; return new Native(...args);
          };
          let first, second;
          try { first = agendaView(); second = agendaView(); }
          finally { Intl.DateTimeFormat = Native; }
          state.data.events = [{title: 'Laat', start: '2026-03-29T22:30:00Z',
            end: '2026-03-29T23:00:00Z'}, {title: 'Hele dag', all_day: true,
            start: '2026-03-29', end: '2026-03-30'}];
          const amsterdam = eventsFor('2026-03-29').map(e => e.title);
          state.data.config.timezone = 'UTC';
          const utc = eventsFor('2026-03-29').map(e => e.title);
          return {constructions, same: first === second, amsterdam, utc,
            end: eventsFor('2026-03-30').map(e => e.title)};
        }""",
        module_base(page),
    )
    assert result["constructions"] <= 12
    assert result["same"]
    assert result["amsterdam"] == ["Hele dag"]
    assert set(result["utc"]) == {"Hele dag", "Laat"}
    assert result["end"] == []


@pytest.mark.parametrize("tab,selector", [("home", "#ha-dashboard"), ("photos", "#photo")])
def test_refresh_preserves_integration_element(dashboard, tab, selector):
    page = dashboard
    page.route("**/fake-ha", lambda route: route.fulfill(body="<p>Fictief HA</p>"))
    page.route(
        "**/api/photos/*",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>',
        ),
    )

    changed = False
    responses = 0

    def state_response(route):
        nonlocal responses
        responses += 1
        response = route.fetch()
        body = response.json()
        body["config"].update(
            ha_url=page.url.rstrip("/"), ha_dashboard="/fake-ha", slide_seconds=600
        )
        body["groceries"] = [{"id": "g", "name": f"Wijziging {responses}", "done": False}]
        if changed:
            body["config"]["ha_dashboard"] = "/fake-ha?new"
        body["photos"] = [] if changed else [{"id": "fake", "album": "Fictief album"}]
        route.fulfill(response=response, json=body)

    page.route("**/api/state*", state_response)
    base = module_base(page)
    page.evaluate("async base => (await import(base + 'shell.js')).refresh(true)", base)
    page.evaluate(
        "async ({base, tab}) => (await import(base + 'shell.js')).navigate(tab)",
        {"base": base, "tab": tab},
    )
    expect(page.locator(selector)).to_be_visible()
    if tab == "photos":
        expect(page.locator(selector)).to_have_attribute("data-asset-id", "fake")
    page.evaluate("selector => window.originalElement = document.querySelector(selector)", selector)
    result = page.evaluate(
        """async ({base, selector}) => {
          const {state} = await import(base + 'state.js');
          const timer = state.photoTimer;
          await (await import(base + 'shell.js')).refresh(true);
          return {same: window.originalElement === document.querySelector(selector),
            timerSame: timer === state.photoTimer};
        }""",
        {"base": base, "selector": selector},
    )
    assert result["same"]
    if tab == "photos":
        assert result["timerSame"]

    changed = True
    page.evaluate("async base => (await import(base + 'shell.js')).refresh(true)", base)
    if tab == "home":
        expect(page.locator(selector)).to_have_attribute(
            "src", page.url.rstrip("/") + "/fake-ha?new"
        )
        assert page.evaluate(
            "() => window.originalElement !== document.querySelector('#ha-dashboard')"
        )
    else:
        expect(page.locator(selector)).to_have_count(0)
        assert (
            page.evaluate("async base => (await import(base + 'photos.js')).photoCache.size", base)
            == 0
        )


def test_unchanged_overlapping_poll_preserves_calendar(dashboard):
    page = dashboard
    result = page.evaluate(
        """async base => {
          const {refresh} = await import(base + 'shell.js');
          await refresh(true);
          const original = document.querySelector('.workspace');
          const fetch = window.fetch;
          let release, started;
          const ready = new Promise(resolve => started = resolve);
          window.fetch = async (...args) => {
            const response = await fetch(...args);
            if (String(args[0]).includes('/api/state')) {
              await new Promise(resolve => { release = resolve; started(); });
            }
            return response;
          };
          try {
            const running = refresh();
            await ready;
            await refresh();
            release();
            await running;
            return original === document.querySelector('.workspace');
          } finally { window.fetch = fetch; }
        }""",
        module_base(page),
    )
    assert result


def test_selecting_active_photo_tab_keeps_slideshow_running(dashboard):
    page = dashboard

    def state_response(route):
        response = route.fetch()
        body = response.json()
        body["photos"] = [{"id": str(i), "album": "Test"} for i in range(2)]
        body["config"]["slide_seconds"] = 1
        route.fulfill(response=response, json=body)

    page.route("**/api/state*", state_response)
    page.route(
        "**/api/photos/*",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>',
        ),
    )
    page.evaluate(
        "async base => (await import(base + 'shell.js')).refresh(true)", module_base(page)
    )
    button = page.get_by_role("button", name="Immich", exact=True)
    button.click()
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "0")
    page.wait_for_function("document.querySelector('#photo').naturalWidth > 0")
    button.click()
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "1", timeout=3000)

"""Configure the weather and open its independent mobile dialog."""

from urllib.parse import urljoin

import pytest
from conftest import admin_page, login
from playwright.sync_api import expect


def test_weather_settings_and_mobile_popup(dashboard):
    page = dashboard
    page.set_viewport_size({"width": 390, "height": 664})
    place = {"name": "Eindhoven", "latitude": 51.45, "longitude": 5.47}
    expect(page.locator("#weather-toggle")).to_be_hidden()
    login(page)
    admin_page(page, "Dashboard")
    page.get_by_label("Weer naast de klok tonen").check()
    page.get_by_label("Plaatsnaam").fill("Eindhoven")
    page.get_by_role("button", name="Plaats zoeken").click()
    page.get_by_label("Zoekresultaten").select_option(label="Eindhoven")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("#weather-toggle")).to_be_visible()
    saved = page.request.get(urljoin(page.url, "/api/admin/settings")).json()
    assert saved["weather_location"] == place
    assert saved["weather_enabled"] is True

    page.locator("#dialog").press("Escape")
    page.locator("#weather-toggle").click()
    dialog = page.get_by_role("dialog", name="Weer in Eindhoven")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_text("Komende 12 uur")).to_be_visible()
    expect(dialog.locator(".weather-current strong")).to_have_text("0°")
    expect(dialog.locator(".weather-hours li")).to_have_count(12)
    expect(dialog.locator(".weather-days li")).to_have_count(5)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    page.set_viewport_size({"width": 1920, "height": 1080})
    page.locator("#clock-toggle").click()
    expect(page.locator("#clock-dialog")).to_be_visible()


def test_weather_location_can_be_entered_after_search_failure(dashboard):
    page = dashboard
    login(page)
    admin_page(page, "Dashboard")
    page.get_by_label("Plaatsnaam", exact=True).fill("onbekende testplaats")
    page.get_by_role("button", name="Plaats zoeken").click()
    expect(page.get_by_label("Naam van weerlocatie")).to_have_value("onbekende testplaats")
    page.get_by_label("Naam van weerlocatie").fill("Utrecht")
    page.get_by_label("Breedtegraad").fill("52,09")
    page.get_by_label("Lengtegraad").fill("5.12")
    page.get_by_role("button", name="Locatie gebruiken").click()
    expect(page.get_by_text("Gekozen plaats: Utrecht")).to_be_visible()
    with page.expect_response("**/api/admin/settings") as saved:
        page.get_by_role("button", name="Opslaan", exact=True).click()
    assert saved.value.ok
    cfg = page.request.get(urljoin(page.url, "/api/admin/settings")).json()
    assert cfg["weather_location"] == {"name": "Utrecht", "latitude": 52.09, "longitude": 5.12}


def test_weather_search_can_retry_after_dashboard_connection_loss(dashboard):
    page = dashboard
    login(page)
    admin_page(page, "Dashboard")
    page.route("**/api/admin/weather/locations?*", lambda route: route.abort(), times=1)
    page.get_by_label("Plaatsnaam", exact=True).fill("Eindhoven")
    search = page.get_by_role("button", name="Plaats zoeken")
    search.click()
    status = page.locator("#weather-search-status")
    expect(status).to_have_text("Geen verbinding met de server. Probeer opnieuw.")
    expect(page.get_by_label("Naam van weerlocatie")).to_have_value("Eindhoven")

    search.click()
    page.get_by_label("Zoekresultaten").select_option(label="Eindhoven")
    expect(page.get_by_text("Gekozen plaats: Eindhoven")).to_be_visible()
    settings = page.request.get(urljoin(page.url, "/api/admin/settings")).json()
    assert settings["weather_location"]["name"] == "Amsterdam"


def test_old_forecast_does_not_label_yesterday_as_today(dashboard):
    """WEER-02: date labels use the configured zone after a day rollover."""
    from datetime import datetime, timedelta, timezone

    page = dashboard
    login(page)
    admin_page(page, "Dashboard")
    page.get_by_label("Weer naast de klok tonen").check()
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("#admin-feedback")).to_have_text("Opgeslagen")
    page.get_by_role("button", name="Terug naar dashboard", exact=True).click()
    data = page.request.get(urljoin(page.url, "/api/weather")).json()
    first_day = data["forecast"]["daily"][0]["time"]
    page.clock.install(
        time=datetime.fromtimestamp(first_day, timezone.utc) + timedelta(days=1, hours=12)
    )
    page.locator("#weather-toggle").click()
    days = page.locator(".weather-days li strong")
    expect(days.nth(0)).not_to_have_text("Vandaag")
    expect(days.nth(1)).to_have_text("Vandaag")


@pytest.mark.parametrize("size", [(390, 664), (750, 342), (768, 1024), (1440, 1000)])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_weather_popup_matches_dialog_spacing(dashboard, size, theme):
    """WEER-02: weather uses the same content inset and typography as other dialogs."""
    from conftest import PASSWORD

    page = dashboard
    page.set_viewport_size({"width": size[0], "height": size[1]})
    headers = {"X-Family-Request": "1"}
    assert page.request.post(
        urljoin(page.url, "/api/login"), headers=headers, data={"password": PASSWORD}
    ).ok
    cfg = page.request.get(urljoin(page.url, "/api/admin/settings")).json()
    assert page.request.post(
        urljoin(page.url, "/api/admin/settings"),
        headers=headers,
        data=cfg | {"weather_enabled": True},
    ).ok
    page.reload()
    page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
    weather = page.locator("#weather-toggle")
    expect(weather).to_be_in_viewport()
    expect(weather.locator("#weather-temperature")).to_have_css("font-size", "20px")
    expect(weather.locator("#weather-symbol")).to_have_css("font-size", "24px")
    tabs = page.locator(".topbar").get_by_role("tablist", name="Bovenpaneel")
    expect(tabs).to_be_in_viewport()
    assert tabs.bounding_box()["x"] + tabs.bounding_box()["width"] <= weather.bounding_box()["x"]
    weather.click()
    dialog = page.locator("#weather-dialog")
    expect(dialog).to_be_visible()
    styles = dialog.evaluate("""el => {
      const weather = getComputedStyle(el);
      const standard = getComputedStyle(document.querySelector('#dialog-content'));
      return {weather: weather.paddingLeft, standard: standard.paddingLeft};
    }""")
    assert styles["weather"] == styles["standard"]
    assert page.locator("#weather-source").evaluate(
        "el => getComputedStyle(el).color === getComputedStyle(el.querySelector('a')).color"
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert dialog.evaluate("el => el.scrollWidth <= el.clientWidth")
    close = page.locator("#weather-close").bounding_box()
    assert close["width"] >= 48 and close["height"] >= 48

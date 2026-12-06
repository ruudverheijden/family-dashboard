"""Vaste dashboardindeling, uitvergroten en terugkeren uit kindmodus."""

import pytest
from conftest import add_member, login
from playwright.sync_api import expect


@pytest.mark.parametrize("size", [(1080, 1920), (390, 844), (1440, 1000)])
def test_media_and_planner_switch_independently(dashboard, size):
    page = dashboard
    page.set_viewport_size(dict(zip(("width", "height"), size)))
    page.route(
        "**/wall-ha-fixture",
        lambda route: route.fulfill(
            content_type="text/html",
            body="<h1>Mijn HA-dashboard</h1><label>Bediening <input></label>",
        ),
    )
    page.route(
        "**/api/photos/*",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>',
        ),
    )

    def integration_state(route):
        response = route.fetch()
        body = response.json()
        body["config"].update(
            ha_url=page.url.rstrip("/"), ha_dashboard="/wall-ha-fixture", slide_seconds=600
        )
        body["photos"] = [{"id": "first", "album": "Fictief album"}]
        body["members"] = [{"id": "alex", "name": "Alex", "role": "parent"}]
        route.fulfill(response=response, json=body)

    page.route("**/api/state*", integration_state)
    page.reload()
    page.get_by_role("button", name="3 dagen", exact=True).click()
    expect(page.get_by_role("button", name="Wandscherm")).to_have_count(0)
    tabs = page.get_by_role("tablist", name="Bovenpaneel")
    photos = tabs.get_by_role("tab", name="Immich")
    home = tabs.get_by_role("tab", name="Home Assistant")
    expect(photos).to_have_attribute("aria-selected", "true")
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "first")
    expect(page.locator("#ha-dashboard")).to_have_count(0)

    agenda = page.get_by_role("region", name="Kalender")
    expect(agenda.locator("[data-timeline-day]")).to_have_count(3)
    original_period = agenda.locator(".calendar-time-scroll").get_attribute("data-days")
    agenda.get_by_role("button", name="Volgende 3 dagen").click()
    member_filter = agenda.locator('[data-member="alex"]')
    member_filter.click()
    scroll = agenda.locator(".calendar-time-scroll")
    expect(scroll).not_to_have_attribute("data-days", original_period)
    selected_period = scroll.get_attribute("data-days")
    scroll.evaluate("element => element.scrollTop = 426")

    photos.focus()
    photos.press("ArrowDown")
    expect(home).to_be_focused()
    expect(home).to_have_attribute("aria-selected", "true")
    expect(photos).to_have_attribute("aria-selected", "false")
    expect(page.locator("#photo")).to_have_count(0)
    iframe = page.locator("#ha-dashboard")
    expect(iframe).to_have_attribute("src", page.url.rstrip("/") + "/wall-ha-fixture")
    frame = page.frame_locator("#ha-dashboard")
    expect(frame.get_by_role("heading", name="Mijn HA-dashboard")).to_be_visible()
    frame.get_by_role("textbox", name="Bediening").fill("Bewaarde invoer in HA")

    media_box = page.locator("#wall-media").bounding_box()
    frame_box = iframe.bounding_box()
    agenda_box = agenda.bounding_box()
    assert frame_box["width"] == pytest.approx(media_box["width"], abs=2)
    assert frame_box["height"] == pytest.approx(media_box["height"], abs=2)
    assert agenda_box["y"] >= media_box["y"] + media_box["height"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    photos.click()
    expect(iframe).to_be_hidden()
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "first")
    home.click()
    expect(frame.get_by_role("textbox", name="Bediening")).to_have_value("Bewaarde invoer in HA")
    expect(scroll).to_have_attribute("data-days", selected_period)
    expect(member_filter).to_have_attribute("aria-pressed", "true")
    assert scroll.evaluate("element => element.scrollTop") == 426

    pane = page.locator("#dashboard-pane")
    pane.evaluate("pane => pane.scrollTop = 64")
    pane_scroll = pane.evaluate("pane => pane.scrollTop")
    page.get_by_role("button", name="Vergroten").click()
    expect(agenda).to_be_hidden()
    expect(page.locator(".topbar")).to_be_in_viewport()
    expect(frame.get_by_role("textbox", name="Bediening")).to_have_value("Bewaarde invoer in HA")
    page.get_by_role("button", name="Sluiten", exact=True).click()
    expect(agenda).to_be_visible()
    expect(scroll).to_have_attribute("data-days", selected_period)
    assert scroll.evaluate("element => element.scrollTop") == 426
    assert pane.evaluate("pane => pane.scrollTop") == pane_scroll

    nav = page.get_by_role("navigation", name="Hoofdnavigatie")
    nav.get_by_role("button", name="Spelletjes").click()
    games = page.get_by_role("region", name="Spelletjes")
    expect(games.get_by_role("heading", name="Spelletjes", exact=True)).to_be_visible()
    expect(frame.get_by_role("textbox", name="Bediening")).to_have_value("Bewaarde invoer in HA")
    photos.click()
    expect(games).to_be_visible()
    page.get_by_role("button", name="Diavoorstelling pauzeren").click()
    page.locator("#photo").evaluate("img => img.dataset.reused = 'yes'")
    page.get_by_role("button", name="Vergroten").click()
    expect(games).to_be_hidden()
    expect(page.locator("#photo")).to_have_attribute("data-reused", "yes")
    page.keyboard.press("Escape")
    expect(games).to_be_visible()
    expect(page.get_by_role("button", name="Diavoorstelling hervatten")).to_be_visible()
    expect(page.locator("#photo")).to_have_attribute("data-reused", "yes")

    nav.get_by_role("button", name="Kalender").click()
    with page.expect_response(lambda response: "period=week" in response.url):
        agenda.get_by_role("button", name="Week", exact=True).click()
    expect(agenda.locator("[data-timeline-day]")).to_have_count(7)
    page.locator("#dashboard-pane").evaluate("pane => pane.scrollTop = pane.scrollHeight")
    expect(page.locator("#wall-media")).to_be_in_viewport()


def test_child_mode_fills_dashboard_and_returns_to_the_parent_view(dashboard):
    page = dashboard
    login(page)
    add_member(page)
    page.get_by_role("tab", name="Home Assistant").click()
    page.get_by_role("button", name="Spelletjes", exact=True).click()
    child = page.get_by_role("button", name="Kindmodus voor Alex")
    child.click()

    expect(page.get_by_role("heading", name="Hoi Alex!")).to_be_visible()
    expect(page.locator("#wall-media")).to_be_hidden()
    expect(page.get_by_role("button", name="Beheerinstellingen")).to_be_hidden()
    expect(page.get_by_role("button", name="Toon grote klok")).to_be_visible()
    expect(page.get_by_role("button", name="Kalender", exact=True)).to_be_hidden()
    expect(page.get_by_role("button", name="Boodschappen", exact=True)).to_be_hidden()
    page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
        "button", name="Spelletjes"
    ).click()
    expect(page.locator("#wall-media")).to_be_hidden()
    page.get_by_role("button", name="Kindmodus sluiten").click()
    expect(child).to_be_focused()
    expect(page.get_by_role("tab", name="Home Assistant")).to_have_attribute(
        "aria-selected", "true"
    )
    expect(page.get_by_role("region", name="Spelletjes")).to_be_visible()

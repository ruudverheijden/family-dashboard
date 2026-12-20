"""Vaste dashboardindeling, uitvergroten en terugkeren uit kindmodus."""

import re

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
    tabs = page.locator(".topbar").get_by_role("tablist", name="Bovenpaneel")
    photos = tabs.get_by_role("tab", name="Immich")
    home = tabs.get_by_role("tab", name="Home Assistant")
    expect(tabs).to_have_attribute("aria-orientation", "horizontal")
    expect(photos).to_be_in_viewport()
    expect(home).to_be_in_viewport()
    photo_tab = photos.bounding_box()
    home_tab = home.bounding_box()
    assert photo_tab["y"] == pytest.approx(home_tab["y"], abs=1)
    assert photo_tab["x"] + photo_tab["width"] <= home_tab["x"]
    expand = page.locator(".wall-controls #wall-expand").bounding_box()
    tablist = tabs.bounding_box()
    assert 0 <= expand["x"] - tablist["x"] - tablist["width"] <= 8
    assert expand["y"] + expand["height"] / 2 == pytest.approx(
        tablist["y"] + tablist["height"] / 2, abs=1
    )
    if size[0] <= 900:
        expect(home.get_by_text("Home Assistant")).to_be_hidden()
        expect(photos.get_by_text("Immich")).to_be_hidden()
    else:
        expect(home.get_by_text("Home Assistant")).to_be_visible()
        expect(photos.get_by_text("Immich")).to_be_visible()
    expect(photos).to_have_attribute("aria-selected", "true")
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "first")
    expect(page.locator("#ha-dashboard")).to_have_count(0)

    agenda = page.get_by_role("region", name="Kalender")
    expect(agenda.locator("[data-timeline-day]")).to_have_count(3)
    original_period = agenda.locator(".calendar-time-scroll").get_attribute("data-days")
    agenda.get_by_role("button", name="Volgende 3 dagen").click()
    scroll = agenda.locator(".calendar-time-scroll")
    expect(scroll).not_to_have_attribute("data-days", original_period)
    selected_period = scroll.get_attribute("data-days")
    scroll.evaluate("element => element.scrollTop = 426")

    photos.focus()
    photos.press("ArrowRight")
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
    pane_box = page.locator("#dashboard-pane").bounding_box()
    assert media_box["x"] == pytest.approx(pane_box["x"], abs=1)
    assert media_box["width"] == pytest.approx(pane_box["width"], abs=1)
    assert media_box["x"] >= 8
    assert size[0] - media_box["x"] - media_box["width"] >= 8
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    photos.click()
    expect(iframe).to_be_hidden()
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "first")
    home.click()
    expect(frame.get_by_role("textbox", name="Bediening")).to_have_value("Bewaarde invoer in HA")
    expect(scroll).to_have_attribute("data-days", selected_period)
    assert scroll.evaluate("element => element.scrollTop") == 426

    pane = page.locator("#dashboard-pane")
    # Expanding the media panel can temporarily reduce the planner's scroll range.
    pane.evaluate("pane => pane.scrollTop = pane.scrollHeight")
    pane_scroll = pane.evaluate("pane => pane.scrollTop")
    page.get_by_role("button", name="Vergroten").click()
    expect(agenda).to_be_hidden()
    expect(tabs).to_be_visible()
    photos.click()
    expect(page.locator("#photo")).to_be_visible()
    expect(agenda).to_be_hidden()
    home.click()
    expect(page.locator(".topbar")).to_be_in_viewport()
    expect(frame.get_by_role("textbox", name="Bediening")).to_have_value("Bewaarde invoer in HA")
    page.get_by_role("button", name="Sluiten", exact=True).click()
    expect(agenda).to_be_visible()
    expect(tabs).to_be_visible()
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


def test_child_mode_uses_lower_pane_and_returns_to_the_parent_view(dashboard):
    page = dashboard
    login(page)
    add_member(page)
    page.get_by_role("tab", name="Home Assistant").click()
    page.get_by_role("button", name="Spelletjes", exact=True).click()
    child = page.get_by_role("button", name="Kindmodus voor Alex")
    header = page.locator(".topbar").bounding_box()
    previous_media = page.locator("#wall-media").bounding_box()
    child.click()
    assert page.locator(".topbar").bounding_box() == header
    assert page.locator("#wall-media").bounding_box() == previous_media

    expect(page.get_by_role("heading", name="Hoi Alex!")).to_be_visible()
    expect(page.locator("#wall-media")).to_be_in_viewport()
    expect(page.get_by_role("tablist", name="Bovenpaneel")).to_be_visible()
    media = page.locator("#wall-media").bounding_box()
    pane = page.locator("#dashboard-pane").bounding_box()
    assert media["y"] + media["height"] <= pane["y"]
    expect(page.locator("#wall-panel-home")).to_be_visible()
    page.get_by_role("tab", name="Immich").click()
    expect(page.locator("#wall-panel-photos")).to_be_visible()
    page.get_by_role("tab", name="Home Assistant").click()
    expect(page.locator(".topbar #admin")).to_be_visible()
    expect(page.get_by_role("button", name="Toon grote klok")).to_be_visible()
    expect(page.get_by_role("button", name="Kalender", exact=True)).to_be_hidden()
    expect(page.get_by_role("button", name="Boodschappen", exact=True)).to_be_hidden()
    page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
        "button", name="Spelletjes"
    ).click()
    expect(page.locator("#wall-media")).to_be_in_viewport()
    close = page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
        "button", name="Kindmodus sluiten"
    )
    expect(close.locator("svg")).to_be_visible()
    expect(close).to_have_text("")
    close.click()
    expect(child).to_be_focused()
    expect(page.get_by_role("tab", name="Home Assistant")).to_have_attribute(
        "aria-selected", "true"
    )
    expect(page.get_by_role("region", name="Spelletjes")).to_be_visible()


def test_previous_header_still_mounts_media(dashboard):
    page = dashboard

    def previous_header(route):
        response = route.fetch()
        html = response.text()
        profiles = re.search(r'<div id="child-profile-switcher"[^>]*></div>', html)[0]
        close = re.search(r'<button [^>]*id="child-mode-close"[^>]*>.*?</button>', html)[0]
        html = html.replace(profiles, "").replace(close, "")
        html = re.sub(r'<div class="wall-tabs"[^>]*></div>', profiles + close, html)
        html = html.replace('<div class="dashboard-tab-buttons">', "").replace(
            "</div></nav>", "</nav>"
        )
        route.fulfill(response=response, body=html)

    page.route(page.url, previous_header)
    page.reload()
    expect(page.locator("#wall-panel-photos")).to_be_visible()
    page.get_by_role("tab", name="Home Assistant").click()
    expect(page.locator("#wall-panel-home")).to_be_visible()
    expect(page.locator(".dashboard-nav #child-profile-switcher")).to_have_count(1)
    expect(page.locator(".dashboard-nav #child-mode-close")).to_have_count(1)


@pytest.mark.smoke
def test_dashboard_split_persists_and_restores_after_expansion(dashboard):
    page = dashboard
    page.set_viewport_size({"width": 1920, "height": 1080})
    divider = page.get_by_role("separator", name="Hoogte bovenpaneel")
    expect(divider).to_have_attribute("aria-valuenow", "40")
    media = page.locator("#wall-media")
    initial_height = media.bounding_box()["height"]
    handle = divider.bounding_box()
    page.mouse.move(handle["x"] + handle["width"] / 2, handle["y"] + handle["height"] / 2)
    page.mouse.down()
    page.mouse.move(handle["x"] + handle["width"] / 2, handle["y"] + 120)
    page.mouse.up()
    expect(divider).not_to_have_attribute("aria-valuenow", "40")
    adjusted_height = media.bounding_box()["height"]
    assert adjusted_height > initial_height
    top = page.locator(".topbar")
    nav = page.get_by_role("navigation", name="Hoofdnavigatie")
    before = [top.bounding_box(), nav.bounding_box()]
    page.get_by_role("button", name="Vergroten").click()
    expect(divider).to_be_hidden()
    assert [top.bounding_box(), nav.bounding_box()] == before
    assert media.bounding_box()["height"] > adjusted_height
    page.get_by_role("button", name="Sluiten", exact=True).click()
    assert media.bounding_box()["height"] == pytest.approx(adjusted_height, abs=1)
    page.get_by_role("button", name="Vergroten").click()
    nav.get_by_role("button", name="Spelletjes").click()
    expect(page.get_by_role("region", name="Spelletjes")).to_be_visible()
    assert media.bounding_box()["height"] == pytest.approx(adjusted_height, abs=1)
    page.reload()
    expect(divider).to_be_visible()
    assert media.bounding_box()["height"] == pytest.approx(adjusted_height, abs=1)


@pytest.mark.only_browser("chromium")
@pytest.mark.browser_context_args(
    has_touch=True, is_mobile=True, viewport={"width": 1920, "height": 1080}
)
@pytest.mark.smoke
def test_wall_controls_support_touch_in_chromium(dashboard):
    page = dashboard
    assert page.evaluate("matchMedia('(pointer: coarse)').matches")
    nav = page.get_by_role("navigation", name="Hoofdnavigatie")
    nav_bounds = nav.bounding_box()
    page.get_by_role("tab", name="Home Assistant", exact=True).tap()
    expect(page.get_by_role("tabpanel", name="Home Assistant")).to_be_visible()
    media = page.locator("#wall-media").bounding_box()
    assert 8 <= media["x"] <= 16
    assert 8 <= 1920 - media["x"] - media["width"] <= 16
    page.get_by_role("button", name="Vergroten").tap()
    expect(page.locator("#dashboard-pane")).to_be_hidden()
    assert nav.bounding_box() == nav_bounds

    nav.get_by_role("button", name="Spelletjes", exact=True).tap()
    expect(page.get_by_role("region", name="Spelletjes")).to_be_visible()
    page.get_by_role("tab", name="Immich", exact=True).tap()
    expect(page.get_by_role("tabpanel", name="Immich")).to_be_visible()
    assert nav.bounding_box() == nav_bounds


def test_paused_slideshow_resumes_after_idle(dashboard):
    page = dashboard
    page.route(
        "**/api/photos/*",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>',
        ),
    )

    def photos_state(route):
        response = route.fetch()
        body = response.json()
        body["photos"] = [
            {"id": "first", "album": "Test"},
            {"id": "second", "album": "Test"},
        ]
        body["config"]["slide_seconds"] = 5
        route.fulfill(response=response, json=body)

    page.route("**/api/state*", photos_state)
    page.clock.install()
    page.reload()
    pause = page.get_by_role("button", name="Diavoorstelling pauzeren")
    expect(pause).to_be_visible()
    expect(page.locator("#photo")).to_have_js_property("complete", True)
    pause.click()
    resume = page.get_by_role("button", name="Diavoorstelling hervatten")
    expect(resume).to_be_visible()
    original = page.locator("#photo").get_attribute("data-asset-id")
    page.clock.fast_forward(59000)
    page.locator(".topbar").dispatch_event("pointerdown")
    page.clock.fast_forward(59000)
    expect(resume).to_be_visible()
    page.clock.fast_forward(2000)
    expect(pause).to_be_visible()
    page.clock.fast_forward(6000)
    expect(page.locator("#photo")).not_to_have_attribute("data-asset-id", original)


@pytest.mark.smoke
def test_expanded_photo_wall_rotates_and_returns_to_single_photo(dashboard):
    page = dashboard
    page.set_viewport_size({"width": 1920, "height": 1080})
    page.emulate_media(reduced_motion="reduce")

    def photos_state(route):
        response = route.fetch()
        body = response.json()
        body["photos"] = [
            {
                "id": str(i),
                "album": "Test",
                **(
                    {"location": "Sorrento, Italië", "taken_date": "2025-07-18"}
                    if i % 4 == 0
                    else {"taken_date": "2025-10-12"}
                    if i % 4 == 1
                    else {"location": "Veluwe, Nederland"}
                    if i % 4 == 2
                    else {}
                ),
            }
            for i in range(8)
        ]
        route.fulfill(response=response, json=body)

    def photo(route):
        index = int(route.request.url.split("/")[-1])
        width, height = [(90, 160), (240, 90), (160, 90), (120, 90)][index % 4]
        route.fulfill(
            content_type="image/svg+xml",
            body=(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
                '<rect width="100%" height="100%" fill="#537f91"/></svg>'
            ),
        )

    page.route("**/api/state*", photos_state)
    page.route("**/api/photos/*", photo)
    page.reload()
    expect(page.locator("#photo")).to_have_attribute("data-asset-id", "0")
    page.get_by_role("button", name="Vergroten").click()
    stage = page.locator(".photo-wall")
    media = page.locator("#wall-media")
    expect(stage).to_have_css("background-color", "rgb(0, 0, 0)")
    expect(media).to_have_css("border-radius", "0px")
    expect(media).to_have_css("border-width", "0px")
    assert stage.bounding_box() == media.bounding_box()
    assert stage.bounding_box()["x"] == 0
    assert stage.bounding_box()["width"] == 1920
    tiles = page.locator(".photo-wall .photo-print:not(.photo-leaving)")
    expect(tiles).to_have_count(3)
    assert set(tiles.evaluate_all("(imgs) => imgs.map(img => img.dataset.assetId)")) == {
        "0",
        "1",
        "2",
    }

    def check_prints():
        page.wait_for_function("""() => {
            const prints = [...document.querySelectorAll('.photo-wall .photo-print:not(.photo-leaving)')];
            return prints.length > 0 && prints.every(print => {
            const img = print.querySelector('img');
            const style = getComputedStyle(print);
            const border = parseFloat(style.borderLeftWidth);
            const width = parseFloat(getComputedStyle(img).width);
            const height = parseFloat(getComputedStyle(img).height);
            const ratio = img.naturalWidth / img.naturalHeight;
            const bounds = print.getBoundingClientRect();
            const stage = print.parentElement.getBoundingClientRect();
            return img.naturalWidth && getComputedStyle(img).objectFit === 'contain' &&
                style.borderLeftColor === 'rgb(255, 255, 255)' && border > 0 &&
                style.borderRadius === '0px' && style.boxShadow !== 'none' &&
                Math.abs(width - height * ratio) <= 2 * (1 + ratio) &&
                Math.abs(parseFloat(style.rotate)) <= 3 &&
                bounds.left >= stage.left && bounds.right <= stage.right &&
                bounds.top >= stage.top && bounds.bottom <= stage.bottom;
            });
        }""")

    check_prints()
    first_caption = page.locator('.photo-print[data-asset-id="0"] figcaption')
    expect(first_caption.locator(".print-location")).to_have_text("Sorrento, Italië")
    expect(first_caption.locator("time")).to_have_attribute("datetime", "2025-07-18")
    expect(first_caption.locator("time")).to_have_text("18 jul 2025")
    expect(first_caption).to_have_css("color", "rgb(112, 112, 112)")
    expect(first_caption).to_have_css("font-family", "Caveat, cursive")
    assert page.evaluate("async () => (await document.fonts.load('500 20px Caveat')).length") == 1
    expect(
        page.locator('.photo-print[data-asset-id="1"] figcaption .print-location')
    ).to_have_count(0)
    expect(page.locator('.photo-print[data-asset-id="2"] figcaption time')).to_have_count(0)
    page.get_by_role("button", name="Diavoorstelling pauzeren").click()
    retained = tiles.nth(1)
    retained_id = retained.get_attribute("data-asset-id")
    retained_rotation = retained.evaluate("img => getComputedStyle(img).rotate")
    page.set_viewport_size({"width": 1280, "height": 800})
    page.wait_for_function("""() => {
        const stage = document.querySelector('.photo-wall');
        return [...stage.querySelectorAll('.photo-print')].every(img =>
            img.getBoundingClientRect().right <= stage.getBoundingClientRect().right);
    }""")
    check_prints()
    assert (
        page.locator(f'.photo-print[data-asset-id="{retained_id}"]').evaluate(
            "img => getComputedStyle(img).rotate"
        )
        == retained_rotation
    )
    for _ in range(4):
        page.get_by_role("button", name="Volgende foto").click()
        # Wait for the newly selected photo before sending another navigation.
        page.wait_for_function(
            "(id) => document.querySelector('.photo-wall .photo-print[data-asset-id=\"' + id + '\"]')",
            arg=str(_ + 3),
        )
    expect(tiles).to_have_count(4)
    check_prints()
    expect(page.locator('.photo-print[data-asset-id="7"] figcaption')).to_have_count(0)
    assert len(set(tiles.evaluate_all("(imgs) => imgs.map(img => img.dataset.assetId)"))) == 4
    page.get_by_role("button", name="Vorige foto").click()
    expect(tiles).to_have_count(3)
    page.keyboard.press("Escape")
    expect(page.locator("#photo")).to_be_visible()
    expect(page.locator(".photo-wall")).to_have_count(0)
    assert media.bounding_box()["x"] > 0
    expect(media).not_to_have_css("border-radius", "0px")
    expect(page.get_by_role("button", name="Diavoorstelling hervatten")).to_be_visible()

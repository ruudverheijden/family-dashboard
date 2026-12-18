"""Deep links, history, draft protection and preview from a real browser."""

import pytest
from conftest import PASSWORD, admin_page, login, section
from playwright.sync_api import expect


@pytest.mark.smoke
def test_admin_deep_link_authenticates_and_stays_open_on_reload(dashboard, server):
    page = dashboard
    url = f"{server}/beheer/koppelingen/home-assistant"
    page.goto(url)
    expect(page.get_by_label("Beheerwachtwoord")).to_be_visible()
    popup = page.get_by_role("dialog", name="Beheer openen")
    expect(popup.locator("#dialog-content")).to_have_css("padding-left", "26px")
    expect(popup.locator("#dialog-content")).not_to_have_css("font-size", "20px")
    expect(page.get_by_label("Dashboardpad")).to_have_count(0)
    assert page.request.get(server + "/api/admin/settings").status == 401
    page.get_by_label("Beheerwachtwoord").fill(PASSWORD)
    page.get_by_role("button", name="Ontgrendelen").click()
    expect(page.locator("#admin-page-title")).to_have_text("Home Assistant")
    expect(page).to_have_url(url)
    expect(page.get_by_role("button", name="Dashboard testen")).to_be_disabled()

    page.reload()
    expect(page.locator("#admin-page-title")).to_have_text("Home Assistant")
    page.get_by_role("button", name="Terug naar dashboard").click()
    expect(page).to_have_url(server + "/")
    expect(page.locator("#dialog")).not_to_be_visible()


def test_admin_reload_with_frontend_from_newer_version(page, server):
    def serve_older_dashboard(route):
        response = route.fetch()
        body = response.text().replace('<meta name="admin-routes" content="enabled">', "")
        route.fulfill(response=response, body=body)

    page.route(server + "/", serve_older_dashboard)
    page.route(
        server + "/beheer**",
        lambda route: route.fulfill(status=404, json={"detail": "Not Found"}),
    )
    page.goto(server + "/")
    login(page)
    admin_page(page, "Back-up en herstel")
    url = f"{server}/#/beheer/back-up-en-herstel"
    expect(page).to_have_url(url)

    response = page.reload()
    assert response.status == 200
    assert response.headers["content-type"].startswith("text/html")
    expect(page.locator("#admin-page-title")).to_have_text("Back-up en herstel")
    expect(page).to_have_url(url)
    page.get_by_role("button", name="Terug naar dashboard").click()
    expect(page).to_have_url(server + "/")


def test_browser_back_protects_admin_draft_and_restores_dashboard(dashboard, server):
    page = dashboard
    section(page, "Boodschappen")
    login(page)
    expect(page).to_have_url(f"{server}/beheer")
    admin_page(page, "Dashboard")
    url = f"{server}/beheer/dashboard"
    expect(page).to_have_url(url)

    page.get_by_label("Titel", exact=True).fill("Onafgewerkt")
    page.go_back()
    expect(page.locator("#discard-confirmation")).to_be_visible()
    expect(page).to_have_url(url)
    page.get_by_role("button", name="Verder bewerken").click()
    expect(page.get_by_label("Titel", exact=True)).to_have_value("Onafgewerkt")

    page.go_back()
    page.locator("#leave-without-saving").click()
    expect(page.locator("#dialog")).not_to_be_visible()
    expect(page).to_have_url(f"{server}/")
    expect(
        page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
            "button", name="Boodschappen"
        )
    ).to_have_attribute("aria-current", "page")
    page.go_forward()
    expect(page.locator("#admin-page-title")).to_have_text("Dashboard")
    expect(page.get_by_label("Titel", exact=True)).not_to_have_value("Onafgewerkt")
    expect(page).to_have_url(url)


def test_home_assistant_preview_reports_only_the_selected_observation(dashboard, server):
    page = dashboard
    host = "http://homeassistant.example.test:8123"
    login(page)
    admin_page(page, "Koppelingen")
    page.locator('[data-admin-page="home"]').click()
    page.get_by_label("Serveradres", exact=True).fill(host)
    page.get_by_label("Dashboardpad", exact=True).fill("/dashboard-family/overview")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("#admin-feedback")).to_have_text("Opgeslagen")
    expected = f"{host}/dashboard-family/overview"
    preview = page.locator("#home-check-frame")
    frame = page.frame_locator("#home-check-frame")

    def serve(route):
        assert route.request.url == expected
        route.fulfill(content_type="text/html", body="<h1>Aanmelden bij Home Assistant</h1>")

    page.route(expected, serve)
    page.get_by_role("button", name="Dashboard testen").click()
    expect(preview).to_have_attribute("src", expected)
    expect(frame.get_by_role("heading", name="Aanmelden bij Home Assistant")).to_be_visible()
    expect(page.get_by_role("link", name="Openen in een nieuw tabblad")).to_have_attribute(
        "href", expected
    )
    expect(page.locator("#integration-status")).to_contain_text("Nog niet gecontroleerd")
    page.get_by_label("Wat zie je?").select_option("login")
    expect(page.locator("#integration-status")).to_contain_text("Aanmelden nodig")

    admin_page(page, "Koppelingen")
    expect(page.locator('[data-admin-page="home"]')).to_contain_text("Aanmelden nodig")
    page.locator('[data-admin-page="home"]').click()
    page.get_by_label("Dashboardpad", exact=True).fill("/nieuw/dashboard")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("#admin-feedback")).to_have_text("Opgeslagen")
    expect(page.locator("#integration-status")).to_contain_text("Nog niet gecontroleerd")
    expect(page).to_have_url(f"{server}/beheer/koppelingen/home-assistant")

"""The admin navigation identifies the running server release on each page."""

import pytest
from conftest import admin_page, login
from playwright.sync_api import expect


@pytest.mark.parametrize("path", ["/", "/static/index.html"])
def test_admin_footer_reports_running_release(dashboard, server, path):
    page = dashboard
    page.goto(server + path)
    version = page.request.get(server + "/api/health").json()["version"]
    login(page)
    footer = page.locator("#admin-version")
    expect(footer).to_have_text(f"Samen · versie {version}")
    footer.scroll_into_view_if_needed()
    expect(footer).to_be_visible()
    admin_page(page, "Back-up en herstel")
    expect(page.get_by_role("heading", name="Back-up en herstel", exact=True)).to_be_visible()
    expect(footer).to_have_text(f"Samen · versie {version}")
    footer.scroll_into_view_if_needed()
    expect(footer).to_be_visible()

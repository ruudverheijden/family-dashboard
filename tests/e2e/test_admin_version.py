"""The admin navigation identifies the running server release on each page."""

from conftest import admin_page, login
from playwright.sync_api import expect


def test_admin_footer_reports_running_release(dashboard):
    page = dashboard
    version = page.request.get(page.url + "api/health").json()["version"]
    login(page)
    footer = page.locator("#admin-version")
    expect(footer).to_have_text(f"Samen · versie {version}")
    footer.scroll_into_view_if_needed()
    expect(footer).to_be_visible()
    admin_page(page, "Dit scherm")
    expect(page.get_by_role("heading", name="Dit scherm", exact=True)).to_be_visible()
    expect(footer).to_have_text(f"Samen · versie {version}")
    footer.scroll_into_view_if_needed()
    expect(footer).to_be_visible()

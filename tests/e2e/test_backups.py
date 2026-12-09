"""SYS-06: browser export, preview and restore with synthetic family data."""

import uuid
from urllib.parse import urljoin

import pytest
from conftest import PASSWORD, admin_page, login
from playwright.sync_api import expect


@pytest.mark.parametrize("kind", ["test", "full"])
def test_admin_export_and_import(dashboard, tmp_path, kind):
    page = dashboard
    login(page)
    admin_page(page, "Back-up en herstel")
    response = page.request.post(
        urljoin(page.url, "/api/entities/members"),
        headers={"X-Family-Request": "1"},
        data={
            "request_id": str(uuid.uuid4()),
            "id": str(uuid.uuid4()),
            "version": 0,
            "action": "save",
            "body": {"name": "Alex", "color": "#aabbcc", "role": "child"},
        },
    )
    assert response.ok
    page.locator("#backup-kind").select_option(kind)
    with page.expect_download() as downloaded:
        page.get_by_role("button", name="Export downloaden").click()
    path = tmp_path / "family.db"
    downloaded.value.save_as(path)
    expect(page.get_by_role("button", name="Huidige database vervangen")).to_be_hidden()
    page.get_by_text("Een back-up herstellen", exact=True).click()
    page.locator("#backup-file").set_input_files(path)
    expect(page.locator("#backup-preview")).to_contain_text("1 gezinsleden")
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Huidige database vervangen").click()
    page.get_by_label("Beheerwachtwoord").fill(PASSWORD)
    page.get_by_role("button", name="Ontgrendelen").click()
    expect(page.locator("#admin-page-title")).to_have_text("Back-up en herstel")
    expect(page.get_by_role("button", name="Koppelingen hervatten")).to_be_visible()
    page.get_by_role("button", name="Koppelingen hervatten").click()
    expect(page.get_by_role("button", name="Koppelingen hervatten")).to_be_hidden()

import json
from datetime import datetime
from zoneinfo import ZoneInfo

from conftest import admin_page, login, section
from playwright.sync_api import expect

from app.db import Database
from app.integrations.contacts import birthday


def test_birthdays_visible_in_agenda_and_shared_acknowledgment(dashboard, tmp_path):
    page = dashboard
    login(page)
    admin_page(page, "Koppelingen")
    page.get_by_role("button", name="Contacten").click()
    expect(page.get_by_role("heading", name="Contacten", exact=True)).to_be_visible()
    page.get_by_role("button", name="Infomaniak / CardDAV toevoegen").click()
    page.get_by_role("button", name="Google Contacts toevoegen").click()
    expect(page.locator(".contact-account")).to_have_count(2)
    expect(page.get_by_label("OAuth-client-ID")).to_be_visible()
    page.locator(".contact-account").nth(1).get_by_role(
        "button", name="Contactaccount verwijderen"
    ).click()
    page.get_by_label("CardDAV-serveradres").fill("http://127.0.0.1:1")
    page.get_by_label("Gebruikersnaam").fill("test")
    page.get_by_label("App-wachtwoord", exact=True).fill("fictional")
    page.get_by_label("Tijdstip melding").fill("00:00")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.get_by_text("Opgeslagen", exact=True)).to_be_visible()
    expect(page.locator("#sync-now")).to_be_enabled()
    database = Database(tmp_path / "data")
    today = datetime.now(ZoneInfo("Europe/Amsterdam")).date()
    person = birthday("Jarige testpersoon", today.month, today.day, 2000)
    with database.connect() as db:
        cfg = json.loads(db.execute("SELECT body FROM settings").fetchone()[0])
        aid = cfg["contact_accounts"][0]["id"]
        db.execute(
            "INSERT INTO birthday_contacts VALUES (?,?,?,?)",
            (aid, person["id"], today.isoformat(), json.dumps(person)),
        )
    page.get_by_role("button", name="Terug naar dashboard").click()
    notice = page.locator("#birthday-notifications")
    expect(notice).to_contain_text("Jarige testpersoon")
    expect(page.locator(".all-day-event").filter(has_text="Jarige testpersoon")).to_be_visible()
    page.set_viewport_size({"width": 390, "height": 664})
    section(page, "Boodschappen")
    expect(notice).to_be_visible()
    page.reload()
    expect(notice).to_be_visible()
    second = page.context.new_page()
    try:
        second.goto(page.url)
        expect(second.locator("#birthday-notifications")).to_contain_text("Jarige testpersoon")
        notice.get_by_role("button", name="Verjaardag van Jarige testpersoon afhandelen").click()
        expect(notice).to_be_hidden()
        expect(second.locator("#birthday-notifications")).to_be_hidden()
        section(page, "Agenda")
        expect(page.locator(".all-day-event").filter(has_text="Jarige testpersoon")).to_be_visible()
        page.reload()
        expect(notice).to_be_hidden()
    finally:
        second.close()

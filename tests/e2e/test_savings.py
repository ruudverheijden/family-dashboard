"""Parents create a goal, children fund it, and parents close it."""

from urllib.parse import urljoin
from uuid import uuid4

from conftest import admin_page, login
from playwright.sync_api import expect


def test_family_savings_on_two_profiles(dashboard):
    page = dashboard
    login(page)
    headers = {"X-Family-Request": "1"}
    for name in ("Alex", "Sam"):
        member_id = str(uuid4())
        assert page.request.post(
            urljoin(page.url, "/api/entities/members"),
            headers=headers,
            data={
                "request_id": str(uuid4()),
                "id": member_id,
                "version": 0,
                "body": {"name": name, "color": "#aa7755"},
            },
        ).ok
        assert page.request.post(
            urljoin(page.url, "/api/admin/points/adjustments"),
            headers=headers,
            data={"request_id": str(uuid4()), "member_id": member_id, "amount": 4},
        ).ok

    admin_page(page, "Punten en beloningen")
    page.get_by_role("button", name="Spaardoel beheren").click()
    expect(page.get_by_role("heading", name="Gezamenlijk spaardoel")).to_be_visible()
    page.get_by_label("Titel", exact=True).fill("Naar de bioscoop")
    page.get_by_label("Doel in sterren").fill("3")
    page.get_by_role("button", name="Doel starten").click()
    expect(page.get_by_text("0 van 3 sterren")).to_be_visible()
    page.get_by_role("button", name="Terug naar dashboard", exact=True).click()

    def contribute(name, amount):
        page.get_by_role("button", name=f"Kindmodus voor {name}", exact=True).click()
        page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
            "button", name="Beloningen", exact=True
        ).click()
        card = page.get_by_role("region", name="Samen sparen")
        expect(card.get_by_role("heading", name="Naar de bioscoop")).to_be_visible()
        page.get_by_role("button", name="Bijdragen", exact=True).click()
        page.get_by_label("Aantal sterren").fill(str(amount))
        expect(page.get_by_text(f"Je houdt {4 - amount} sterren over.")).to_be_visible()
        page.get_by_role("button", name="Bijdrage bevestigen").click()

    contribute("Alex", 1)
    expect(page.get_by_text("1 van 3 sterren")).to_be_visible()
    page.get_by_role("button", name="Kindmodus sluiten").click()
    contribute("Sam", 2)
    expect(page.get_by_role("heading", name="Samen gelukt!")).to_be_visible()
    page.get_by_role("button", name="Sluiten", exact=True).click()
    expect(page.get_by_text("3 van 3 sterren")).to_be_visible()
    page.get_by_role("button", name="Kindmodus sluiten").click()
    page.get_by_role("button", name="Beheerinstellingen").click()
    admin_page(page, "Punten en beloningen")
    page.get_by_role("button", name="Spaardoel beheren").click()
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Doel afronden").click()
    expect(page.get_by_text("Afgerond · 3 sterren", exact=False)).to_be_visible()

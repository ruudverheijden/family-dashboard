import re
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin

import pytest
from browser_helpers import expect_audio, install_audio_probe
from conftest import PASSWORD, add_member, login
from playwright.sync_api import expect


@pytest.mark.smoke
def test_goal_timer_fullscreen_minimize_pause_extend_and_expire(dashboard):
    page = dashboard
    page.set_viewport_size({"width": 390, "height": 664})
    page.evaluate("localStorage.setItem('samen-screen', JSON.stringify({christmas:'off'}))")
    install_audio_probe(page)
    now = datetime.now(timezone.utc)
    page.clock.set_fixed_time(now)
    nav = page.locator("#timer-toggle")
    dialog = page.locator("#family-timer")
    expect(nav).to_be_in_viewport(ratio=1)
    nav.click()
    expect_audio(page, "tones", 0)
    expect(dialog).to_be_visible()
    assert dialog.locator("[data-timer-minutes]").all_text_contents() == ["2", "3", "5", "10", "15"]
    expect(dialog.get_by_role("textbox")).to_have_count(0)
    expect(dialog.get_by_text("Geluid aan")).to_have_count(0)
    dialog.get_by_role("button", name="2", exact=True).click()
    with page.expect_request("**/static/audio/routine-success-6297.mp3"):
        dialog.get_by_role("button", name="Start timer").click()
    expect(dialog.locator("#timer-remaining")).to_have_text("02:00")
    assert dialog.bounding_box()["width"] == pytest.approx(390, abs=1)
    assert dialog.bounding_box()["height"] == pytest.approx(664, abs=1)
    for width, height in [(390, 664), (750, 342), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        expect(dialog.locator(".timer-dial")).to_be_in_viewport(ratio=1)
        for control in dialog.locator(".timer-live-actions button").all():
            expect(control).to_be_in_viewport(ratio=1)
        assert dialog.evaluate("el => el.scrollWidth <= el.clientWidth")
    page.set_viewport_size({"width": 390, "height": 664})
    expect_audio(page, "tones", 3)
    expect_audio(page, "tone-peak", 0.21)
    page.clock.set_fixed_time(now + timedelta(seconds=60))
    expect(dialog.locator("#timer-remaining")).to_have_text("01:00")
    expect(dialog).to_have_attribute("data-phase", "urgent")
    expect_audio(page, "tones", 6)
    dialog.get_by_role("button", name="Pauzeren").click()
    page.clock.set_fixed_time(now + timedelta(seconds=90))
    expect(dialog.locator("#timer-remaining")).to_have_text("01:00")
    dialog.get_by_role("button", name="1 minuut").click()
    expect(dialog.locator("#timer-remaining")).to_have_text("02:00")
    expect(dialog).to_have_attribute("data-phase", "normal")
    dialog.get_by_role("button", name="Hervatten").click()
    dialog.get_by_role("button", name="Minimaliseren").click()
    expect(dialog).to_be_hidden()
    expect(nav).to_have_text("02:00")
    page.get_by_role("button", name="Boodschappen", exact=True).click()
    page.clock.set_fixed_time(now + timedelta(seconds=200))
    expect(nav).to_have_text("00:10")
    expect_audio(page, "tones", 9)
    page.clock.set_fixed_time(now + timedelta(seconds=210))
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role("heading", name="De tijd is voorbij!")).to_be_visible()
    expect(dialog.locator(".timer-result-icon")).to_have_text("🙁")
    expect_audio(page, "playbacks", 1)
    expect_audio(page, "tones", 9)
    dialog.get_by_role("button", name="Sluiten").click()
    expect(nav).to_have_text("Timer")
    expect(dialog).to_be_hidden()


def test_regular_timer_resume_and_stop(dashboard):
    page = dashboard
    page.evaluate("localStorage.setItem('samen-screen', JSON.stringify({christmas:'off'}))")
    install_audio_probe(page)
    now = datetime.now(timezone.utc)
    page.clock.set_fixed_time(now)
    nav = page.locator("#timer-toggle")
    dialog = page.locator("#family-timer")
    nav.click()
    types = dialog.get_by_role("group", name="Timertype")
    expect(types.get_by_role("button")).to_have_count(2)
    types.get_by_role("button", name=re.compile("Gewone timer")).click()
    dialog.get_by_role("button", name="3", exact=True).click()
    expect(dialog.get_by_role("button", name="Favoriet")).to_have_count(0)
    dialog.get_by_role("button", name="Start timer").click()
    dialog.get_by_role("button", name="Minimaliseren").click()
    page.clock.set_fixed_time(now + timedelta(seconds=130))
    page.evaluate("localStorage.setItem('samen-screen', JSON.stringify({christmas:'on'}))")
    page.reload()
    expect(nav).to_have_text("00:50")
    nav.click()
    expect(dialog).to_have_attribute("data-phase", "normal")
    expect(dialog.get_by_role("button", name="Klaar!")).to_have_count(0)
    with page.expect_request("**/static/audio/santa-ho-ho-ho.mp3"):
        page.clock.set_fixed_time(now + timedelta(seconds=180))
    expect(dialog.get_by_role("heading", name="De tijd is voorbij!")).to_be_visible()
    expect_audio(page, "playbacks", 1)
    expect_audio(page, "tones", 0)
    expect(dialog.locator(".timer-result-icon")).to_have_text("⏰")
    dialog.get_by_role("button", name="Sluiten").click()
    nav.click()
    dialog.get_by_role("button", name="Start timer").click()
    dialog.get_by_role("button", name="Stoppen").click()
    expect(nav).to_have_text("Timer")
    expect(dialog).to_be_hidden()


def add_two_children(page):
    login(page)
    add_member(page, name="Alex")
    page.get_by_role("button", name="Beheerinstellingen", exact=True).click()
    add_member(page, name="Sam")
    return {
        m["name"]: m["id"]
        for m in page.request.get(urljoin(page.url, "/api/state")).json()["members"]
    }


def expect_children_selected(dialog):
    profiles = dialog.get_by_role("group", name="Voor wie?")
    for name in ["Alex", "Sam"]:
        button = profiles.get_by_role("button", name=name, exact=True)
        expect(button.locator(".avatar img")).to_be_visible()
        expect(button).to_have_attribute("aria-pressed", "true")


def test_goal_timer_completed_early(dashboard):
    page = dashboard
    add_two_children(page)
    page.locator("#timer-toggle").click()
    dialog = page.locator("#family-timer")
    expect_children_selected(dialog)
    sam = dialog.get_by_role("button", name="Sam", exact=True)
    sam.click()
    expect(sam).to_have_attribute("aria-pressed", "false")
    dialog.get_by_role("button", name="Sluiten").click()
    page.locator("#timer-toggle").click()
    expect_children_selected(dialog)
    dialog.get_by_role("button", name="Punt meer").click()
    expect(dialog.locator("#timer-points-value")).to_have_text("±1")
    dialog.get_by_role("button", name="Start timer").click()
    expect(dialog.get_by_role("heading", name="Doeltimer", exact=True)).to_be_visible()
    alex = dialog.get_by_role("button", name="Klaar voor Alex")
    alex.click()
    expect(alex).to_have_attribute("aria-pressed", "true")
    expect(dialog.locator("#timer-remaining")).to_be_visible()
    dialog.get_by_role("button", name="Klaar voor Sam").click()
    expect(dialog.get_by_role("heading", name="Iedereen is klaar!")).to_be_visible()
    expect(dialog.locator("#timer-review-total")).to_have_text("Pluspunten: +2 · minpunten: 0")
    assert not [
        t
        for t in page.request.get(urljoin(page.url, "/api/state")).json()["point_transactions"]
        if t["reason"] in ("timer-penalty", "timer-reward")
    ]
    dialog.get_by_role("button", name="Bevestigen").click()
    expect(dialog.get_by_role("heading", name="Goed gedaan!")).to_be_visible()
    expect(dialog.locator(".timer-result-icon")).to_have_text("😊")
    awarded = [
        t
        for t in page.request.get(urljoin(page.url, "/api/state")).json()["point_transactions"]
        if t["reason"] == "timer-reward"
    ]
    assert len(awarded) == 2
    assert all(t["amount"] == 1 for t in awarded)
    dialog.get_by_role("button", name="Sluiten").click()
    expect(page.locator("#timer-toggle")).to_have_text("Timer")


def test_goal_timer_points_review_requires_parent_and_restores_after_reload(dashboard):
    page = dashboard
    members = add_two_children(page)
    headers = {"X-Family-Request": "1"}
    for name, amount in [("Alex", 5), ("Sam", 2)]:
        response = page.request.post(
            urljoin(page.url, "/api/admin/points/adjustments"),
            headers=headers,
            data={
                "request_id": str(uuid.uuid4()),
                "member_id": members[name],
                "amount": amount,
            },
        )
        assert response.ok
    assert page.request.post(urljoin(page.url, "/api/logout"), headers=headers).ok
    page.reload()
    now = datetime.now(timezone.utc)
    page.clock.set_fixed_time(now)
    page.get_by_role("button", name="Kindmodus voor Alex").click()
    page.locator("#timer-toggle").click()
    dialog = page.locator("#family-timer")
    expect_children_selected(dialog)
    dialog.get_by_role("button", name=re.compile("Gewone timer")).click()
    expect(dialog.get_by_role("button", name="Sam", exact=True)).to_have_attribute(
        "aria-pressed", "false"
    )
    expect(dialog.locator("#timer-points")).to_be_hidden()
    dialog.get_by_role("button", name=re.compile("Doeltimer")).click()
    expect_children_selected(dialog)
    for _ in range(3):
        dialog.get_by_role("button", name="Punt meer").click()
    dialog.get_by_role("button", name="2", exact=True).click()
    dialog.get_by_role("button", name="Start timer").click()
    dialog.get_by_role("button", name="Klaar voor Alex").click()
    page.clock.set_fixed_time(now + timedelta(minutes=2))
    expect(dialog.get_by_text("Is het doel behaald?")).to_be_visible()
    expect(dialog.get_by_role("button", name="Ja, doel behaald voor Alex")).to_have_attribute(
        "aria-pressed", "true"
    )
    expect(dialog.get_by_role("button", name="Bevestigen")).to_be_disabled()
    dialog.get_by_role("button", name="Nee, doel niet behaald voor Sam").click()
    expect(dialog.locator("#timer-review-total")).to_have_text("Pluspunten: +3 · minpunten: −2")
    page.reload()
    expect(dialog.get_by_role("button", name="Nee, doel niet behaald voor Sam")).to_have_attribute(
        "aria-pressed", "true"
    )
    expect(dialog.locator("#timer-review-total")).to_have_text("Pluspunten: +3 · minpunten: −2")
    dialog.get_by_role("button", name="Bevestigen").click()
    expect(dialog.get_by_label("Beheerwachtwoord")).to_be_visible()
    state = page.request.get(urljoin(page.url, "/api/state")).json()
    assert state["balances"][members["Alex"]]["balance"] == 5
    assert state["balances"][members["Sam"]]["balance"] == 2
    dialog.get_by_label("Beheerwachtwoord").fill(PASSWORD)
    dialog.get_by_role("button", name="Bevestigen").click()
    expect(dialog.locator(".timer-result-icon")).to_have_text("🙁")
    expect(dialog.locator(".timer-result-members")).to_contain_text("Sam · Niet behaald")
    expect(dialog.locator(".timer-result-members")).to_contain_text("−2 punten")
    expect(dialog.locator(".timer-result-members")).to_contain_text("+3 punten")
    state = page.request.get(urljoin(page.url, "/api/state")).json()
    assert state["balances"][members["Alex"]]["balance"] == 8
    assert state["balances"][members["Sam"]]["balance"] == 0
    assert len([t for t in state["point_transactions"] if t["reason"] == "timer-penalty"]) == 1
    assert len([t for t in state["point_transactions"] if t["reason"] == "timer-reward"]) == 1
    dialog.get_by_role("button", name="Sluiten").click()
    expect(page.locator("#timer-toggle")).to_have_text("Timer")

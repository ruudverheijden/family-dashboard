from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from conftest import add_member, login, save, section
from playwright.sync_api import expect


@pytest.mark.parametrize("kind", ["taak", "routine"])
def test_reminder_countdown(dashboard, kind, browser_name):
    page = dashboard
    target = datetime.now(ZoneInfo("Europe/Amsterdam")).replace(
        second=0, microsecond=0
    ) + timedelta(minutes=5)
    if browser_name == "firefox":
        # The Linux Firefox runner may have no output audio device.
        # Count scheduled tone starts without relying on the audio hardware.
        page.evaluate("""() => {
          window.notes = 0;
          window.AudioContext = class {
            state = 'running';
            currentTime = 0;
            destination = {};
            createOscillator() {
              return {
                frequency: {setValueAtTime() {}},
                connect() {return this;},
                start() {window.notes++;},
                stop() {}
              };
            }
            createGain() {
              return {
                gain: {setValueAtTime() {}, exponentialRampToValueAtTime() {}},
                connect() {return this;}
              };
            }
          };
        }""")
    login(page)
    add_member(page)
    section(page, "Taken" if kind == "taak" else "Routines")
    page.get_by_role("button", name="Nieuwe " + kind, exact=True).click()
    page.get_by_label("Titel", exact=True).fill("Naar school")
    page.get_by_label("Alex", exact=True).check()
    page.get_by_label("Startdatum").fill(target.date().isoformat())
    if kind == "routine":
        page.get_by_label("Titel stap 1").fill("Tas pakken")
    row = page.locator(".reminder-row")
    expect(row).to_be_hidden()
    page.get_by_label("Slimme herinnering").check()
    row.get_by_label("Tijdstip").fill(target.strftime("%H:%M"))
    row.get_by_label("Minuten vooraf", exact=True).fill("3")
    warning = row.get_by_label("Laatste waarschuwing")
    warning.fill("3")
    assert not warning.evaluate("el => el.checkValidity()")
    warning.fill("2")
    if browser_name != "firefox":
        page.evaluate("""() => {
          window.notes=0;
          const start=OscillatorNode.prototype.start;
          OscillatorNode.prototype.start=function(...args){window.notes++;return start.apply(this,args)};
        }""")
    page.get_by_text("Geluid testen").click()
    page.wait_for_function("() => window.notes===3")
    save(page)
    page.set_viewport_size({"width": 390, "height": 664})
    timer = page.locator("#reminder-clock strong")
    for seconds, label, count in [
        (180, "03:00", 6),
        (121, "02:01", 6),
        (120, "02:00", 9),
        (60, "01:00", 9),
        (10, "00:10", 9),
        (0, "00:00", 13),
    ]:
        page.clock.set_fixed_time(target - timedelta(seconds=seconds))
        expect(timer).to_have_text(label)
        assert timer.evaluate("el => el.parentElement.classList.contains('urgent')") == (
            seconds <= 120
        )
        assert page.evaluate("window.notes") == count
    assert timer.evaluate("el => el.scrollWidth <= el.clientWidth")
    page.get_by_text("Stop voor nu").click()
    page.reload()
    expect(page.locator("#admin")).to_be_visible()
    page.wait_for_function(
        """() => Object.keys(sessionStorage).some(k => k.startsWith("reminder:") && sessionStorage[k]==="stopped")"""
    )
    page.wait_for_timeout(1200)
    expect(timer).to_have_count(0)

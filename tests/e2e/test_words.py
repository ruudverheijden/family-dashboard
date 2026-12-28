"""Word-game acceptance with simulated local speech and real session storage."""

import pytest
from browser_helpers import install_audio_probe, pause_clock
from playwright.sync_api import expect
from test_games import active, assert_fullscreen_celebration, assert_lower_half, prepare

from app.games import words
from app.games.word_catalog import SPELLING


def correct_answer(board):
    q = board["question"]
    options = q["options"]
    if board["level"] == 1:
        return next(i for i, item in enumerate(options) if item["word"].startswith(q["onset"]))
    if board["level"] == 2:
        family = words.RHYME_WORDS[q["picture"]["word"]]
        return next(i for i, item in enumerate(options) if item["word"] in family)
    return options.index(SPELLING[q["picture"]["word"]][q["active_slot"]])


@pytest.mark.parametrize("level", [1, 2, 3, 4])
def test_words_levels_hints_audio_and_completion(dashboard, level):
    page = dashboard
    page.set_viewport_size({"width": 390, "height": 664})
    # This is deliberately a simulated media player; it does not assert audible speech.
    page.add_init_script(
        """(() => {
            window.wordAudio = [];
            window.Audio = class {
                constructor(src) { this.src = src; }
                play() {
                    if (this.src.includes('/audio/words/')) {
                        window.wordAudio.push(this.src);
                        document.documentElement.dataset.testWordAudio = String(window.wordAudio.length);
                    }
                    queueMicrotask(() => this.onended?.());
                    return Promise.resolve();
                }
                pause() {}
            };
        })();"""
    )
    install_audio_probe(page, reload=False)
    page.clock.install()
    url, member = prepare(page, christmas="on" if level == 4 else "off")
    page.locator('[data-buy-game="words"]').click()
    picker = page.locator("#words-picker")
    assert_lower_half(picker)
    expect(picker.locator("[data-word-level]")).to_have_count(4)
    picker.get_by_role("button", name="Annuleren").click()
    assert page.request.get(url + "/api/state").json()["balances"][member]["available"] == 30
    page.locator('[data-buy-game="words"]').click()
    picker.locator(f'[data-word-level="{level}"]').click()
    picker.get_by_role("button", name="Start voor 5 punten").click()
    dialog = page.locator("#game-dialog")
    expect(dialog).to_be_visible()
    session = active(page, url)
    assert session["expires_at"] is None
    assert session["board"]["level"] == level
    expect(dialog.locator(".words-stars span")).to_have_count(10)
    expect(dialog.locator("#game-countdown")).to_be_empty()

    replay = dialog.get_by_role("button", name="Beluister de opdracht")
    expect(page.locator("html")).to_have_attribute("data-test-word-audio", "2")
    before = page.evaluate("window.wordAudio.length")
    replay.click()
    expect(page.locator("html")).to_have_attribute("data-test-word-audio", str(before + 2))
    if level <= 2:
        preview = dialog.locator("[data-word-listen]").first
        before = page.evaluate("window.wordAudio.length")
        preview.click()
        expect(page.locator("html")).to_have_attribute("data-test-word-audio", str(before + 1))
        assert active(page, url)["board"]["completed"] == 0

    dialog.get_by_role("button", name="Geluid uitzetten").click()
    before = page.evaluate("window.wordAudio.length")
    replay.click()
    assert page.evaluate("window.wordAudio.length") == before
    for width, height in [(390, 664), (750, 342), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        assert_lower_half(dialog)
        for button in dialog.locator("[data-word-answer]").all():
            size = button.bounding_box()
            assert size["width"] >= 48 and size["height"] >= 48
    page.set_viewport_size({"width": 390, "height": 664})
    answer = correct_answer(session["board"])
    wrong = (answer + 1) % len(session["board"]["question"]["options"])
    for attempt in (1, 2):
        with page.expect_response("**/api/game-sessions/*/actions") as response:
            dialog.locator(f'[data-word-answer="{wrong}"]').click()
        assert response.value.json()["board"]["mistakes"] == attempt
        expect(dialog.locator(".words-feedback")).to_have_attribute("data-feedback", "mistake")
        if attempt == 1:
            expect(dialog.locator(".words-hint")).to_have_count(0)
            expect(dialog.locator(f'[data-word-answer="{wrong}"]')).to_be_enabled()
        else:
            expect(dialog.locator(".words-hint")).to_have_count(1)
    assert active(page, url)["board"]["question"]["hint"] == answer
    dialog.locator(f'[data-word-answer="{answer}"]').click()
    expect(dialog.locator(".words-feedback")).to_have_attribute("data-feedback", "correct")
    session = active(page, url)

    # Reopening restores the confirmed word or grapheme progress, not the clock.
    page.reload()
    page.get_by_role("button", name="Spelletjes", exact=True).click()
    page.locator(".game-profiles button").filter(has_text="Alex").click()
    page.get_by_role("button", name="Verder spelen").click()
    expect(dialog).to_be_visible()
    assert active(page, url) == session
    dialog.get_by_role("button", name="Geluid uitzetten").click()
    pause_clock(page, install=False)
    page.clock.fast_forward(181_000)
    expect(dialog.locator("#game-countdown")).to_be_empty()
    while session["status"] == "active":
        answer = correct_answer(session["board"])
        with page.expect_response("**/api/game-sessions/*/actions") as response:
            dialog.locator(f'[data-word-answer="{answer}"]').click()
        session = response.value.json()
        if session["status"] == "active":
            board = session["board"]
            expect(dialog.locator(".words-stars .filled")).to_have_count(board["completed"])
            if level == 4:
                expect(dialog.locator(".words-slots .filled")).to_have_count(
                    board["question"]["active_slot"]
                )
    assert session["status"] == "completed"
    assert session["board"]["completed"] == 10
    if level == 4:
        assert_fullscreen_celebration(page, "christmas", {"🎅", "🎄", "🎁", "🔔", "❄️", "⭐"})
    else:
        assert_fullscreen_celebration(page, "words", {"📚", "🔤", "⭐", "🎉"})


@pytest.mark.parametrize("completed_elsewhere", [False, True])
def test_words_confirmed_stop_returns_directly(dashboard, completed_elsewhere):
    page = dashboard
    url, member = prepare(page)
    page.locator('[data-buy-game="words"]').click()
    page.locator('[data-word-level="1"]').click()
    page.locator("[data-words-start]").click()
    dialog = page.locator("#game-dialog")
    confirmation = page.locator("#game-stop-confirmation")
    expect(dialog).to_be_visible()
    session = active(page, url)
    dialog.get_by_role("button", name="Stoppen", exact=True).click()
    confirmation.get_by_role("button", name="Verder spelen").click()
    expect(confirmation).to_be_hidden()
    assert active(page, url) == session

    if completed_elsewhere:
        # A second screen finishes the same session between confirmation and the
        # stop request. The server rejects the stale stop, then sync sees completion.
        def finish_elsewhere(route):
            import uuid

            current = session
            while current["status"] == "active":
                result = page.request.post(
                    url + f"/api/game-sessions/{current['id']}/actions",
                    headers={"X-Family-Request": "1"},
                    data={
                        "request_id": str(uuid.uuid4()),
                        "version": current["version"],
                        "action": "move",
                        "value": correct_answer(current["board"]),
                    },
                )
                assert result.ok
                current = result.json()
            assert current["status"] == "completed"
            response = route.fetch()
            assert response.status == 409
            route.fulfill(response=response)

        page.route("**/api/game-sessions/*/actions", finish_elsewhere)

    dialog.get_by_role("button", name="Stoppen", exact=True).click()
    confirmation.get_by_role("button", name="Ja, stoppen").click()
    expect(dialog).to_be_hidden()
    expect(confirmation).to_be_hidden()
    expect(page.locator("#game-done")).to_have_count(0)
    expect(page.locator("#game-celebration-dialog")).to_have_count(0)
    current = page.request.get(url + f"/api/game-sessions/{session['id']}").json()
    assert current["status"] == ("completed" if completed_elsewhere else "stopped")
    assert page.request.get(url + "/api/state").json()["balances"][member]["available"] == 25

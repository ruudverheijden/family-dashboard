"""Game acceptance uses a real server and a local, fictitious Immich upstream."""

import base64
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from browser_helpers import expect_audio, install_audio_probe, pause_clock
from conftest import PASSWORD, admin_page
from playwright.sync_api import expect

HEAD = {"X-Family-Request": "1"}
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAEUlEQVR4nGNwSvbFihiGlgQAoWE8gZo0HtoAAAAASUVORK5CYII="
)


def test_games_open_below_immich(dashboard):
    photos = dashboard.get_by_role("tab", name="Immich", exact=True)
    album_picker = dashboard.get_by_role("button", name="Albums kiezen")
    expect(album_picker).to_be_visible()

    dashboard.get_by_role("button", name="Spelletjes", exact=True).click()
    expect(dashboard.get_by_role("heading", name="Spelletjes", exact=True)).to_be_visible()
    expect(photos).to_have_attribute("aria-selected", "true")
    expect(album_picker).to_be_visible()


def prepare(page, christmas="off"):
    page.add_init_script(
        f"localStorage.setItem('samen-screen', JSON.stringify({{christmas:'{christmas}'}}))"
    )
    url = page.url.rstrip("/")
    assert page.request.post(url + "/api/login", headers=HEAD, data={"password": PASSWORD}).ok
    member_id = str(uuid.uuid4())
    assert page.request.post(
        url + "/api/entities/members",
        headers=HEAD,
        data={
            "request_id": str(uuid.uuid4()),
            "id": member_id,
            "version": 0,
            "body": {"name": "Alex", "color": "#aa7755"},
        },
    ).ok
    assert page.request.post(
        url + "/api/admin/points/adjustments",
        headers=HEAD,
        data={
            "request_id": str(uuid.uuid4()),
            "member_id": member_id,
            "amount": 30,
            "reason": "Fictieve test",
        },
    ).ok
    page.reload()
    page.get_by_role("button", name="Spelletjes", exact=True).click()
    page.locator(".game-profiles button").filter(has_text="Alex").click()
    return url, member_id


def active(page, url):
    return page.request.get(url + "/api/state").json()["game_sessions"][0]


def assert_lower_half(dialog):
    expect(dialog).to_be_visible()
    dialog.evaluate("""dialog => {
        const bounds = dialog.getBoundingClientRect();
        const backdrop = getComputedStyle(dialog, '::backdrop');
        if (bounds.top < innerHeight / 2 || bounds.bottom > innerHeight + 1)
            throw new Error(`Dialog spans ${bounds.top}–${bounds.bottom} at height ${innerHeight}`);
        if (backdrop.top !== '0px' || backdrop.bottom !== '0px' ||
            (backdrop.backdropFilter || backdrop.webkitBackdropFilter) !== 'blur(8px)')
            throw new Error('Expected the blurred backdrop to span the viewport');
    }""")


def assert_fullscreen_celebration(page, variant, icons):
    modal = page.locator("#game-celebration-dialog")
    celebration = modal.locator(f'.routine-celebration[data-variant="{variant}"]')
    expect(modal).to_be_visible()
    expect(celebration).to_be_visible()
    expect(celebration.locator("h2")).to_contain_text("Alex")
    expect(celebration.locator(".routine-celebration-icon")).to_have_count(42)
    assert set(celebration.locator(".routine-celebration-icon").all_text_contents()) == icons
    for width, height in [(390, 664), (750, 342), (1920, 1080), (1080, 1920)]:
        page.set_viewport_size({"width": width, "height": height})
        for locator in [modal, celebration]:
            box = locator.bounding_box()
            assert abs(box["x"]) <= 1 and abs(box["y"]) <= 1, box
            assert abs(box["width"] - width) <= 1 and abs(box["height"] - height) <= 1, box
        assert modal.evaluate("""el => [[1,1],[innerWidth-2,innerHeight-2]].every(
            ([x,y]) => el.contains(document.elementFromPoint(x,y)))""")
        expect(celebration.locator("h2")).to_be_in_viewport(ratio=1)
        expect(modal.get_by_role("button", name="Viering sluiten")).to_be_in_viewport(ratio=1)
    return modal


def test_maze_purchase_resume_complete_and_layout(dashboard):
    p = dashboard
    p.set_viewport_size({"width": 390, "height": 664})
    p.clock.install()
    url, member = prepare(p)
    p.locator('[data-buy-game="maze"]').click()
    expect(p.locator("#game-dialog")).to_be_visible()
    session = active(p, url)
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25
    for width, height in [(390, 664), (750, 342), (768, 1024)]:
        p.set_viewport_size({"width": width, "height": height})
        assert_lower_half(p.locator("#game-dialog"))
        buttons = {
            direction: p.locator(f'[data-direction="{direction}"]').bounding_box()
            for direction in ("up", "left", "right", "down")
        }
        up, left, right, down = (buttons[key] for key in ("up", "left", "right", "down"))
        assert left["x"] < up["x"] == down["x"] < right["x"]
        assert up["y"] < left["y"] == right["y"] < down["y"]
        assert all(
            box["width"] >= 48 - 0.001 and box["height"] >= 48 - 0.001 for box in buttons.values()
        )
    p.set_viewport_size({"width": 390, "height": 664})
    stop = p.get_by_role("button", name="Stoppen", exact=True)
    confirmation = p.get_by_role("dialog", name="Spel stoppen?")
    stop.click()
    assert_lower_half(confirmation)
    expect(confirmation.get_by_role("button", name="Verder spelen")).to_be_focused()
    p.keyboard.press("ArrowRight")
    confirmation.get_by_role("button", name="Verder spelen").click()
    expect(confirmation).to_be_hidden()
    expect(stop).to_be_focused()
    stop.click()
    p.keyboard.press("Escape")
    expect(confirmation).to_be_hidden()
    assert active(p, url)["version"] == session["version"]
    # Polling must not rebuild the player or lose focus.
    right = p.get_by_role("button", name="Rechts", exact=True)
    with p.expect_request_finished(
        lambda request: request.url.endswith(f"/game-sessions/{session['id']}")
    ):
        right.focus()
    expect(right).to_be_focused()
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()
    p.get_by_role("button", name="Verder spelen").click()
    assert active(p, url)["id"] == session["id"]
    assert active(p, url)["expires_at"] == session["expires_at"]
    grid = session["board"]["grid"]
    queue = [((1, 1), [])]
    seen = {(1, 1)}
    while queue:
        (x, y), path = queue.pop(0)
        if (x, y) == (7, 7):
            break
        for direction, dx, dy in [
            ("Rechts", 1, 0),
            ("Links", -1, 0),
            ("Omhoog", 0, -1),
            ("Omlaag", 0, 1),
        ]:
            target = x + dx, y + dy
            if target not in seen and not grid[target[1]][target[0]]:
                seen.add(target)
                queue.append((target, path + [direction]))
    for index, direction in enumerate(path):
        if index == len(path) - 1:
            # Keep the 4.6-second auto-dismiss from racing the viewport and focus checks.
            pause_clock(p, install=False)
        with p.expect_response("**/actions"):
            p.get_by_role("button", name=direction, exact=True).click()
    modal = assert_fullscreen_celebration(p, "maze", {"🐭", "🧀", "⭐", "🎉"})
    expect(modal.get_by_role("button", name="Viering sluiten")).to_be_focused()
    p.keyboard.press("Escape")
    expect(modal).to_have_count(0)
    expect(p.locator("#game-done")).to_be_focused()
    assert_lower_half(p.locator("#game-dialog"))
    expect(p.get_by_text("Goed gedaan! Je spel is klaar.")).to_be_visible()
    for width, height in [(390, 664), (750, 342), (768, 1024)]:
        p.set_viewport_size({"width": width, "height": height})
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        bounds = p.locator("#game-dialog").bounding_box()
        assert bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= width + 1
    p.get_by_role("button", name="Terug naar het dashboard").click()
    expect(p.locator("#game-dialog")).not_to_be_visible()


@pytest.mark.parametrize(
    "reduced_motion,close_manually",
    [("no-preference", False), ("reduce", False), ("no-preference", True)],
    ids=["celebration", "reduced-motion", "dismiss-celebration"],
)
def test_orchestra_visual_sequence_and_single_session(dashboard, reduced_motion, close_manually):
    p = dashboard
    p.set_viewport_size({"width": 390, "height": 664})
    p.emulate_media(reduced_motion=reduced_motion)
    url, _ = prepare(p)
    pause_clock(p)
    p.locator('[data-buy-game="orchestra"]').click()
    expect(p.locator("#game-dialog")).to_be_visible()
    expect(p.get_by_role("button", name="Geluid uitzetten", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )
    catalog = {
        "frog": ("Kikker", "🐸"),
        "cat": ("Poes", "🐱"),
        "dog": ("Hond", "🐶"),
        "chick": ("Kuiken", "🐤"),
        "cow": ("Koe", "🐮"),
        "sheep": ("Schaap", "🐑"),
        "duck": ("Eend", "🦆"),
        "pig": ("Varken", "🐷"),
    }
    animal_ids = active(p, url)["board"]["animals"]
    names = [catalog[animal][0] for animal in animal_ids]
    expected_icons = {catalog[animal][1] for animal in animal_ids}
    assert len(set(animal_ids)) == 4
    buttons = p.locator("[data-animal]")
    expect(buttons).to_have_count(4)
    assert [button.get_attribute("aria-label") for button in buttons.all()] == names
    slots = p.locator(".orchestra-progress-slot")
    filled = slots.filter(has_text="✓")
    delayed_polls = []
    check_polling = reduced_motion != "reduce" and not close_manually
    for round_number in range(1, 7):
        session = active(p, url)
        assert session["board"]["round"] == round_number
        assert session["board"]["animals"] == animal_ids
        expect(slots).to_have_count(round_number)
        expect(filled).to_have_count(0)
        expect(p.locator(".orchestra-progress")).to_contain_text(f"0 van {round_number} aangeklikt")
        expect(p.locator(".routine-celebration")).to_have_count(0)
        p.clock.fast_forward(4600 + round_number * 800)
        expect(p.locator(".orchestra-progress-slots")).to_be_in_viewport(ratio=1)
        for index, value in enumerate(session["board"]["sequence"]):
            if round_number == 6 and index == 5 and check_polling:
                poll_url = f"**/api/game-sessions/{session['id']}"
                p.route(poll_url, lambda route: delayed_polls.append(route))
                with p.expect_request(poll_url):
                    p.clock.fast_forward(1000)
            button = p.get_by_role("button", name=names[value], exact=True)
            expect(button).to_be_enabled()
            with p.expect_response("**/actions"):
                button.click()
            if index < round_number - 1:
                expect(filled).to_have_count(index + 1)
                expect(slots.nth(index)).to_have_class("orchestra-progress-slot filled")
                expect(p.locator(".orchestra-progress")).to_contain_text(
                    f"{index + 1} van {round_number} aangeklikt"
                )
    if check_polling:
        assert delayed_polls
        for route in delayed_polls:
            route.fulfill(response=route.fetch())
        p.unroute(poll_url)
    celebration = p.locator(
        '#game-celebration-dialog .routine-celebration[data-variant="orchestra"]'
    )
    if reduced_motion == "reduce":
        expect(p.locator("#game-celebration-dialog")).to_have_count(0)
    else:
        expect(celebration).to_be_visible()
        expect(celebration.locator("h2")).to_contain_text("Alex")
        icons = celebration.locator(".routine-celebration-icon").all_text_contents()
        assert len(icons) == 42
        assert set(icons) == expected_icons
        assert_fullscreen_celebration(p, "orchestra", expected_icons)
        p.clock.resume()
        expect(celebration).to_have_css("opacity", "1")
        if close_manually:
            p.get_by_role("button", name="Viering sluiten").click()
            expect(celebration).to_have_count(0)
        else:
            # Check that a subsequent refresh preserves the celebration until it times out.
            with p.expect_request_finished(lambda request: "/api/state" in request.url):
                pass
            expect(celebration).to_have_count(1)
            expect(celebration).to_have_count(0, timeout=5000)
    expect(p.get_by_text("Goed gedaan! Je spel is klaar.")).to_be_visible()
    assert p.request.get(url + "/api/state").json()["game_sessions"] == []
    p.get_by_role("button", name="Terug naar het dashboard").click()
    expect(p.locator("#game-dialog")).not_to_be_visible()


@pytest.fixture
def immich_server(request):
    photo_count = getattr(request, "param", 6)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/api/albums/"):
                body = json.dumps(
                    {
                        "albumName": "Fictief album",
                        "assets": [
                            {"id": f"photo-{i}", "type": "IMAGE"} for i in range(photo_count)
                        ],
                    }
                ).encode()
                mime = "application/json"
            else:
                body, mime = PNG, "image/png"
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()
    thread.join()


def configure_photos(p, url, upstream):
    cfg = p.request.get(url + "/api/admin/settings").json()
    cfg.update(
        immich_url=upstream,
        immich_key="fictional-key",
        albums=["00000000-0000-4000-8000-000000000001"],
    )
    assert p.request.post(url + "/api/admin/settings", headers=HEAD, data=cfg).ok
    assert p.request.post(url + "/api/admin/sync", headers=HEAD).ok
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()


@pytest.mark.smoke
def test_memory_own_photos_and_preflight_failure(dashboard, immich_server):
    p = dashboard
    p.clock.install()
    url, member = prepare(p)
    expect(p.locator('[data-buy-game="memory"]')).to_be_disabled()
    configure_photos(p, url, immich_server)
    p.route("**/api/photos/*", lambda route: route.fulfill(status=503, body="Unavailable"))
    p.locator('[data-buy-game="memory"]').click()
    picker = p.locator("#memory-picker")
    expect(picker.locator('[data-memory-pairs="8"]')).to_be_disabled()
    expect(picker.locator('[data-memory-pairs="10"]')).to_be_disabled()
    picker.locator("[data-memory-start]").click()
    expect(p.locator("#toast")).to_contain_text("geen punten afgeschreven")
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 30
    p.unroute("**/api/photos/*")
    p.locator('[data-buy-game="memory"]').click()
    picker.locator("[data-memory-start]").click()
    expect(p.locator("#game-dialog")).to_be_visible()
    pause_clock(p, install=False)
    session_id = active(p, url)["id"]
    found = {}
    matched = set()
    # Discover pairs through visible cards, without inspecting server-private state.
    for index in range(12):
        if index in matched:
            continue
        with p.expect_response("**/actions"):
            p.locator(f'[data-card="{index}"]').click()
        session = p.request.get(url + f"/api/game-sessions/{session_id}").json()
        photo = session["board"]["cards"][index]
        if photo in found:
            other = found[photo]
            # A previously revealed pair may still be open; choose matching cards in order.
            current_open = session["board"]["open"]
            if other not in current_open and index not in session["board"]["matched"]:
                if len(current_open) == 2:
                    # Next click hides the previous mismatch, so reveal this card again afterwards.
                    with p.expect_response("**/actions"):
                        p.locator(f'[data-card="{other}"]').click()
                    with p.expect_response("**/actions"):
                        p.locator(f'[data-card="{index}"]').click()
                else:
                    with p.expect_response("**/actions"):
                        p.locator(f'[data-card="{other}"]').click()
            matched.update([other, index])
        else:
            found[photo] = index
    expect(
        p.locator('#game-celebration-dialog .routine-celebration[data-variant="memory"]')
    ).to_be_visible()
    p.get_by_role("button", name="Viering sluiten").click()
    expect(p.get_by_text("Goed gedaan! Je spel is klaar.")).to_be_visible()
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25
    p.get_by_role("button", name="Terug naar het dashboard").click()
    p.clock.resume()
    p.locator('[data-buy-game="memory"]').click()
    picker.locator("[data-memory-start]").click()
    expect(p.locator("#game-dialog")).to_be_visible()
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 20
    assert p.request.get(url + "/api/state").json()["game_sessions"] == []


@pytest.mark.parametrize("immich_server", [24], indirect=True)
def test_memory_difficulty_fresh_photos_and_resume(dashboard, immich_server):
    p = dashboard
    url, member = prepare(p)
    configure_photos(p, url, immich_server)
    picker = p.locator("#memory-picker")
    p.locator('[data-buy-game="memory"]').click()
    assert_lower_half(picker)
    picker.locator("[data-memory-cancel]").click()
    expect(picker).to_have_count(0)
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 30

    previous = set()
    for pairs in (6, 8, 10):
        p.locator('[data-buy-game="memory"]').click()
        choice = picker.locator(f'[data-memory-pairs="{pairs}"]')
        choice.click()
        expect(choice).to_have_attribute("aria-pressed", "true")
        with (
            p.expect_response(lambda r: "/api/games/memory/photos?" in r.url) as prepared,
            p.expect_response("**/api/games/memory/sessions") as bought,
        ):
            picker.locator("[data-memory-start]").click()
        selected = prepared.value.json()["photo_ids"]
        assert len(set(selected)) == pairs and not set(selected) & previous
        assert bought.value.request.post_data_json["memory_photo_ids"] == selected
        previous = set(selected)
        expect(p.locator("[data-card]")).to_have_count(2 * pairs)
        expect(p.locator("#game-board")).to_contain_text(f"0 van {pairs} paren gevonden")
        if pairs == 10:
            for width, height in ((390, 664), (750, 342), (1920, 1080)):
                p.set_viewport_size({"width": width, "height": height})
                assert_lower_half(p.locator("#game-dialog"))
                last_card = p.locator("[data-card]").last
                last_card.evaluate("card => card.scrollIntoView({block: 'center'})")
                expect(last_card).to_be_in_viewport(ratio=1)
                assert p.locator(".memory-board").evaluate(
                    "el => el.scrollWidth <= el.clientWidth + 1"
                )
                assert p.locator("[data-card]").last.bounding_box()["width"] >= 48
            with p.expect_response("**/actions"):
                p.locator("[data-card]").last.click()
            started = active(p, url)
            assert started["board"]["cards"][-1] in selected
            p.reload()
            p.get_by_role("button", name="Spelletjes", exact=True).click()
            p.locator(".game-profiles button").filter(has_text="Alex").click()
            p.get_by_role("button", name="Verder spelen", exact=True).click()
            expect(p.locator("[data-card]")).to_have_count(20)
            expect(p.locator("[data-card]").last.locator("img")).to_have_attribute(
                "src", f"/api/photos/{started['board']['cards'][-1]}"
            )
            assert active(p, url) == started
        p.get_by_role("button", name="Stoppen", exact=True).click()
        p.get_by_role("button", name="Ja, stoppen", exact=True).click()
        expect(p.locator("#game-dialog")).to_be_hidden()
        expect(p.locator('[data-buy-game="memory"]')).to_be_enabled()
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 15


def test_game_price_admin_and_child_entry(dashboard):
    p = dashboard
    url, _ = prepare(p)
    p.get_by_role("button", name="Beheerinstellingen", exact=True).click()
    admin_page(p, "Punten en beloningen")
    p.locator('[data-admin-page="game-maze"]').click()
    form = p.locator('[data-game-price="maze"]')
    form.locator("input").fill("7")
    form.get_by_role("button", name="Opslaan").click()
    expect(p.locator("#admin-feedback")).to_have_text("Opgeslagen")
    expect(form).to_be_visible()
    p.get_by_role("button", name="Terug naar dashboard", exact=True).click()
    expect(p.locator('[data-buy-game="maze"]')).to_have_text("Speel voor 7 punten")
    p.get_by_role("button", name="Kindmodus voor Alex").click()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator('[data-buy-game="maze"]').click()
    expect(p.locator("#game-dialog")).to_be_visible()
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)
    p.get_by_role("button", name="Terug naar mijn dag").click()
    expect(p.get_by_role("heading", name="Hoi Alex!")).to_be_visible()
    assert p.request.get(url + "/api/state").json()["game_sessions"] == []


def test_price_save_does_not_change_dashboard_settings(dashboard):
    p = dashboard
    prepare(p)
    p.get_by_role("button", name="Beheerinstellingen", exact=True).click()
    admin_page(p, "Dashboard")
    p.get_by_label("Titel", exact=True).fill("Gezin thuis")
    p.get_by_role("button", name="Opslaan", exact=True).click()
    expect(p.locator("#admin-feedback")).to_have_text("Opgeslagen")

    admin_page(p, "Punten en beloningen")
    p.locator('[data-admin-page="game-memory"]').click()
    form = p.locator('[data-game-price="memory"]')
    form.locator("input").fill("3")
    form.get_by_role("button", name="Opslaan", exact=True).click()
    expect(p.locator("#admin-feedback")).to_have_text("Opgeslagen")
    admin_page(p, "Dashboard")
    expect(p.get_by_label("Titel", exact=True)).to_have_value("Gezin thuis")


def test_uncertain_purchase_and_move_responses_do_not_duplicate(dashboard):
    p = dashboard
    url, member = prepare(p)

    def uncertain_response(route):
        response = route.fetch()
        assert response.ok
        route.fulfill(status=503, json={"detail": "Tijdelijke verbindingsfout"})

    p.route("**/api/games/maze/sessions", uncertain_response)
    p.locator('[data-buy-game="maze"]').click()
    expect(p.locator("#toast")).to_contain_text("Tijdelijke verbindingsfout")
    original = active(p, url)
    p.unroute("**/api/games/maze/sessions")
    # Either the retry button or polling's resume button may be shown first.
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()
    p.get_by_role("button", name="Verder spelen").click()
    assert active(p, url)["id"] == original["id"]
    p.route("**/api/game-sessions/*/actions", uncertain_response)
    p.get_by_role("button", name="Rechts", exact=True).click()
    expect(p.locator("#game-error")).to_contain_text("dezelfde zet opnieuw")
    changed = active(p, url)
    p.unroute("**/api/game-sessions/*/actions")
    with p.expect_response("**/actions"):
        p.get_by_role("button", name="Rechts", exact=True).click()
    assert active(p, url)["version"] == changed["version"]
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25


@pytest.mark.parametrize("size", [(390, 664), (750, 342), (768, 1024), (1280, 900)])
def test_orchestra_countdown_pause_and_header_sound_control(dashboard, size):
    p = dashboard
    p.set_viewport_size({"width": size[0], "height": size[1]})
    url, _ = prepare(p)
    pause_clock(p)
    p.locator('[data-buy-game="orchestra"]').click()
    assert_lower_half(p.locator("#game-dialog"))
    overlay = p.locator(".orchestra-countdown")
    number = p.locator("#orchestra-countdown-number")
    expect(overlay).to_be_visible()
    expect(number).to_have_text("3")
    expect(p.locator("#game-title .game-title-icon")).to_have_text("🎶")
    dialog_box = p.locator("#game-dialog").bounding_box()
    overlay_box = overlay.bounding_box()
    for dimension in ["x", "y", "width", "height"]:
        assert overlay_box[dimension] == pytest.approx(dialog_box[dimension], abs=2)
    number_box = number.bounding_box()
    assert number_box["y"] >= dialog_box["y"]
    assert number_box["y"] + number_box["height"] <= dialog_box["y"] + dialog_box["height"]
    assert (
        abs(
            (number_box["x"] + number_box["width"] / 2)
            - (dialog_box["x"] + dialog_box["width"] / 2)
        )
        <= 1
    )
    expect(overlay).to_have_css("border-radius", "0px")
    assert (
        overlay.evaluate(
            "element => getComputedStyle(element).backdropFilter || getComputedStyle(element).webkitBackdropFilter"
        )
        == "blur(12px)"
    )
    expect(p.locator(".animal-cue")).to_have_count(0)
    expect(p.locator('[data-animal="0"]')).to_be_disabled()
    sound = p.get_by_role("button", name="Geluid uitzetten", exact=True)
    expect(sound).to_have_attribute("aria-pressed", "true")
    expect(sound.locator("svg")).to_have_count(1)
    sound_box = sound.bounding_box()
    stop_box = p.get_by_role("button", name="Stoppen", exact=True).bounding_box()
    assert abs(sound_box["y"] - stop_box["y"]) <= 1
    assert sound_box["x"] + sound_box["width"] <= stop_box["x"]
    sound.click()
    expect(p.get_by_role("button", name="Geluid aanzetten", exact=True)).to_have_attribute(
        "aria-pressed", "false"
    )
    expect(number).to_have_text("3")
    p.clock.run_for(1000)
    expect(number).to_have_text("2")
    p.clock.run_for(1000)
    expect(number).to_have_text("1")
    p.clock.run_for(1000)
    expect(overlay).to_be_hidden()
    expect(p.locator(".animal-cue")).to_have_count(0)
    p.clock.run_for(1499)
    expect(p.locator(".animal-cue")).to_have_count(0)
    p.clock.run_for(1)
    expect(p.locator(".animal-cue")).to_have_count(1)
    p.clock.run_for(900)
    expect(p.locator('[data-animal="0"]')).to_be_enabled()
    repeat = p.get_by_role("button", name="Reeks opnieuw afspelen", exact=True)
    expect(repeat.locator("svg")).to_have_count(1)
    assert repeat.locator("svg").bounding_box()["width"] >= 36
    repeat_box = repeat.bounding_box()
    board_box = p.locator(".animal-board").bounding_box()
    instructions_box = p.locator(".orchestra-instructions").bounding_box()
    assert (
        abs(
            (repeat_box["x"] + repeat_box["width"] / 2)
            - (dialog_box["x"] + dialog_box["width"] / 2)
        )
        <= 1
    )
    # Firefox can report fractional CSS pixels just below the configured gap.
    min_gap = 16 - 0.001
    assert repeat_box["y"] >= board_box["y"] + board_box["height"] + min_gap
    assert board_box["y"] >= instructions_box["y"] + instructions_box["height"] + min_gap
    repeat.evaluate("button => button.scrollIntoView({block: 'center'})")
    expect(repeat).to_be_in_viewport(ratio=1)
    if size[0] >= 768:
        assert dialog_box["width"] > 700
    repeat.click()
    expect(overlay).to_be_hidden()
    p.clock.run_for(400)
    expect(p.locator(".animal-cue")).to_have_count(1)
    p.clock.run_for(900)
    first = active(p, url)["board"]["sequence"][0]
    with p.expect_response("**/actions"):
        p.locator(f'[data-animal="{first}"]').click()
    expect(p.locator(".orchestra-countdown")).to_be_visible()
    expect(p.locator("#orchestra-countdown-number")).to_have_text("3")
    p.clock.run_for(1000)
    expect(p.locator("#orchestra-countdown-number")).to_have_text("2")
    p.clock.run_for(1000)
    expect(p.locator("#orchestra-countdown-number")).to_have_text("1")
    p.clock.run_for(1000)
    expect(p.locator(".orchestra-countdown")).to_be_hidden()
    p.clock.run_for(1499)
    expect(p.locator(".animal-cue")).to_have_count(0)
    p.clock.run_for(1)
    expect(p.locator(".animal-cue")).to_have_count(1)
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)
    p.clock.run_for(5000)
    expect(p.locator(".orchestra-countdown")).to_have_count(0)


@pytest.mark.parametrize("sound_enabled", [True, False])
def test_orchestra_mistake_overlay_error_sound_and_retry(dashboard, sound_enabled):
    p = dashboard
    url, member = prepare(p)
    p.evaluate("""() => {
      window.playedClips = [];
      HTMLMediaElement.prototype.play = function() {
        window.playedClips.push(this.src.split('/').pop());
        return Promise.resolve();
      };
    }""")
    pause_clock(p)
    p.locator('[data-buy-game="orchestra"]').click()
    expect(p.locator("#game-dialog")).to_be_visible()
    if not sound_enabled:
        p.get_by_role("button", name="Geluid uitzetten", exact=True).click()
    p.clock.fast_forward(6000)
    board = active(p, url)["board"]
    first = board["sequence"][0]
    wrong = (first + 1) % 4
    with p.expect_response("**/actions"):
        p.locator(f'[data-animal="{wrong}"]').click()
    feedback = p.locator(".orchestra-feedback")
    expect(feedback).to_be_visible()
    expect(feedback).to_contain_text("Oeps, die volgorde klopt niet.")
    expect(feedback).to_contain_text("dezelfde reeks")
    expect(p.locator(".orchestra-countdown")).to_be_hidden()
    expect(p.locator('[data-animal="0"]')).to_be_disabled()
    played = p.evaluate("window.playedClips")
    names = [f"{animal}.wav" for animal in board["animals"]]
    assert played == ([names[first], names[wrong], "error.wav"] if sound_enabled else [])
    assert active(p, url)["board"]["round"] == 1
    assert active(p, url)["board"]["mistakes"] == 1
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25
    p.clock.run_for(1999)
    expect(feedback).to_be_visible()
    p.clock.run_for(1)
    expect(feedback).to_be_hidden()
    expect(p.locator("#orchestra-countdown-number")).to_have_text("3")
    p.clock.fast_forward(6000)
    with p.expect_response("**/actions"):
        p.locator(f'[data-animal="{first}"]').click()
    expect(p.locator(".orchestra-feedback")).to_be_hidden()
    assert active(p, url)["board"]["feedback"] == ""
    board = active(p, url)["board"]
    assert board["round"] == 2
    slots = p.locator(".orchestra-progress-slot")
    expect(slots).to_have_count(2)
    expect(slots.filter(has_text="✓")).to_have_count(0)
    p.clock.fast_forward(7000)
    with p.expect_response("**/actions"):
        p.locator(f'[data-animal="{first}"]').click()
    expect(slots.filter(has_text="✓")).to_have_count(1)
    wrong_second = (board["sequence"][1] + 1) % 4
    with p.expect_response("**/actions"):
        p.locator(f'[data-animal="{wrong_second}"]').click()
    expect(feedback).to_be_visible()
    expect(slots.filter(has_text="✓")).to_have_count(0)
    assert active(p, url)["board"]["animals"] == board["animals"]
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)
    p.clock.fast_forward(10000)
    expect(p.locator(".orchestra-feedback")).to_have_count(0)


def test_orchestra_local_audio_files_decode_in_browser(dashboard):
    p = dashboard
    result = p.evaluate("""async () => {
      const context = new AudioContext();
      try {
        return await Promise.all(['frog', 'cat', 'dog', 'chick', 'cow', 'sheep', 'duck', 'pig', 'error'].map(async name => {
          const response = await fetch(`/static/audio/orchestra/${name}.wav`);
          if (!response.ok) throw new Error(`Missing ${name}`);
          const buffer = await context.decodeAudioData(await response.arrayBuffer());
          const peak = Math.max(...buffer.getChannelData(0).map(Math.abs));
          return {name, duration: buffer.duration, peak};
        }));
      } finally { await context.close(); }
    }""")
    assert len(result) == 9
    for clip in result:
        assert 0.25 < clip["duration"] < 0.8, clip
        assert 0.05 < clip["peak"] < 0.7, clip


@pytest.mark.smoke
def test_orchestra_recording_can_play_by_default(dashboard):
    p = dashboard
    url, _ = prepare(p)
    p.evaluate("""() => {
      window.audioResults = [];
      const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function() {
        const src = this.src;
        const promise = play.call(this);
        promise.then(() => window.audioResults.push({src, ok: true}),
                     error => window.audioResults.push({src, ok: false, error: error.name}));
        return promise;
      };
    }""")
    pause_clock(p)
    p.locator('[data-buy-game="orchestra"]').click()
    expect(p.get_by_role("button", name="Geluid uitzetten", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )
    board = active(p, url)["board"]
    first = board["sequence"][0]
    p.clock.fast_forward(4500)
    p.wait_for_function("() => window.audioResults.length > 0")
    results = p.evaluate("window.audioResults")
    assert results[0]["ok"], results
    assert results[0]["src"].endswith(f"{board['animals'][first]}.wav")
    expect(p.locator("#orchestra-audio-notice")).to_be_empty()
    p.get_by_role("button", name="Geluid uitzetten", exact=True).click()


@pytest.mark.only_browser("chromium")
@pytest.mark.browser_context_args(
    has_touch=True, is_mobile=True, viewport={"width": 1920, "height": 1080}
)
@pytest.mark.smoke
def test_splits_opens_picker_and_game_by_touch_on_wall_screen(dashboard):
    page = dashboard
    url, member = prepare(page)
    page.locator('[data-buy-game="splits"]').tap()
    picker = page.get_by_role("dialog", name="Splitspalen")
    assert_lower_half(picker)
    choices = picker.locator("[data-splits-total]")
    expect(choices).to_have_count(20)
    for choice in choices.all():
        expect(choice).to_be_in_viewport(ratio=1)
    before_purchase = page.request.get(url + "/api/state").json()
    assert before_purchase["game_sessions"] == []
    assert before_purchase["balances"][member]["available"] == 30

    picker.get_by_role("button", name="17", exact=True).tap()
    start = picker.get_by_role("button", name="Start voor 5 punten")
    expect(start).to_be_in_viewport(ratio=1)
    start.tap()
    expect(page.locator("#splits-picker")).to_be_hidden()
    assert_lower_half(page.locator("#game-dialog"))
    expect(page.locator("#game-dialog .splits-roof")).to_have_text("17")
    expect(page.locator("#game-dialog .number-pad")).to_be_in_viewport(ratio=1)
    assert active(page, url)["board"]["total"] == 17
    assert page.request.get(url + "/api/state").json()["balances"][member]["available"] == 25


def test_splits_picker_touch_keypad_feedback_resume_and_completion(dashboard):
    p = dashboard
    p.set_viewport_size({"width": 390, "height": 664})
    p.clock.install()
    url, member = prepare(p)
    p.locator('[data-buy-game="splits"]').click()
    picker = p.locator("#splits-picker")
    expect(picker).to_be_visible()
    expect(picker.locator("[data-splits-total]")).to_have_count(20)
    picker.locator('[data-splits-total="20"]').click()
    expect(picker.locator(".splits-selection")).to_contain_text("20")
    picker.get_by_role("button", name="Annuleren").click()
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 30
    p.locator('[data-buy-game="splits"]').click()
    picker.locator('[data-splits-total="20"]').click()
    picker.get_by_role("button", name="Start voor 5 punten").click()
    expect(p.locator("#game-dialog")).to_be_visible()
    session = active(p, url)
    assert session["board"]["total"] == 20
    expect(p.locator(".splits-roof")).to_have_text("20")
    assert len(session["board"]["numbers"]) == 6
    for width, height in [(390, 664), (750, 342), (768, 1024), (1920, 1080)]:
        p.set_viewport_size({"width": width, "height": height})
        for button in p.locator("[data-number-key], [data-splits-row]").all():
            box = button.bounding_box()
            assert box["height"] >= 48 - 0.001
            assert box["width"] >= 48 - 0.001
        assert p.locator("#game-dialog").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        tower = p.locator(".splits-tower").bounding_box()
        keys = p.locator(".number-pad").bounding_box()
        assert keys["x"] >= tower["x"] + tower["width"]
    p.set_viewport_size({"width": 390, "height": 664})
    row = p.locator('[data-splits-row="2"]')
    row.click()
    expect(row).to_have_attribute("aria-pressed", "true")
    p.locator('[data-number-key="9"]').click()
    p.locator('[data-number-key="9"]').click()
    expect(row).to_have_text("99")
    p.locator('[data-number-key="delete"]').click()
    expect(row).to_have_text("9")
    p.locator('[data-number-key="9"]').click()
    p.get_by_role("button", name="Controleer antwoord").click()
    expect(p.locator(".splits-feedback")).to_have_text("Probeer het nog eens!")
    expect(row).to_have_attribute("aria-pressed", "true")
    expect(row).to_have_text("–")
    assert active(p, url)["board"]["answers"] == [None] * 6

    def fill_answer(index, answer):
        p.locator(f'[data-splits-row="{index}"]').click()
        for digit in str(answer):
            p.locator(f'[data-number-key="{digit}"]').click()
        p.get_by_role("button", name="Controleer antwoord").click()

    answer = 20 - session["board"]["numbers"][2]
    fill_answer(2, answer)
    expect(row).to_have_text(str(answer))
    expect(row).to_be_disabled()
    expect(p.locator('[data-splits-row="3"]')).to_have_attribute("aria-pressed", "true")
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()
    p.get_by_role("button", name="Verder spelen").click()
    expect(row).to_have_text(str(answer))
    expect(row).to_be_disabled()
    assert active(p, url)["expires_at"] == session["expires_at"]
    for index, number in enumerate(session["board"]["numbers"]):
        if index != 2:
            if index == 5:
                pause_clock(p, install=False)
            fill_answer(index, 20 - number)
            if index != 5:
                expect(p.locator(f'[data-splits-row="{index}"]')).to_be_disabled()
    expect(
        p.locator('#game-celebration-dialog .routine-celebration[data-variant="splits"]')
    ).to_be_visible()
    p.get_by_role("button", name="Viering sluiten").click()
    p.clock.resume()
    expect(p.get_by_text("Goed gedaan! Je spel is klaar.")).to_be_visible()
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25
    p.get_by_role("button", name="Terug naar het dashboard").click()
    p.locator('[data-buy-game="splits"]').click()
    picker.locator('[data-splits-total="1"]').click()
    picker.get_by_role("button", name="Start voor 5 punten").click()
    expect(p.locator("[data-splits-row]")).to_have_count(2)
    session = active(p, url)
    zero = session["board"]["numbers"].index(1)
    fill_answer(zero, 0)
    expect(p.locator(f'[data-splits-row="{zero}"]')).to_have_text("0")
    expect(p.locator(f'[data-splits-row="{zero}"]')).to_have_class("splits-answer solved")
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen").click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)


def test_game_poll_is_single_and_stops_when_page_is_left(dashboard):
    p = dashboard
    p.clock.install()
    url, _ = prepare(p)
    p.locator('[data-buy-game="splits"]').click()
    p.locator('[data-splits-total="1"]').click()
    p.locator("[data-splits-start]").click()
    expect(p.locator("#game-dialog")).to_be_visible()
    # Hold a read-only request open without involving the real network. No
    # second poll may start while it is pending, and pagehide must abort it.
    p.evaluate(r"""() => {
        const original = window.fetch;
        window.gamePolls = [];
        window.fetch = (url, options) => {
            if (/^\/api\/game-sessions\/[^/]+$/.test(url)) {
                window.gamePolls.push(options.signal);
                return new Promise((resolve, reject) => {
                    options.signal?.addEventListener('abort', () => {
                        reject(new DOMException('Aborted', 'AbortError'));
                    }, {once: true});
                });
            }
            return original(url, options);
        };
    }""")
    p.wait_for_function("() => window.gamePolls.length === 1")
    p.clock.fast_forward(2000)
    assert p.evaluate("window.gamePolls.length") == 1
    p.evaluate("window.dispatchEvent(new Event('pagehide'))")
    assert p.evaluate("window.gamePolls[0].aborted")
    p.clock.fast_forward(2000)
    assert p.evaluate("window.gamePolls.length") == 1
    # Browser back/forward restoration should make polling usable again.
    p.evaluate("window.dispatchEvent(new Event('pageshow'))")
    p.wait_for_function("() => window.gamePolls.length === 2")
    expect(p.locator("#game-error")).to_be_empty()
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()
    p.get_by_role("button", name="Verder spelen").click()
    expect(p.locator(".splits-roof")).to_have_text("1")
    current = active(p, url)
    assert current["status"] == "active"
    # Stop on another screen; the next poll must close the original dialog as well.
    response = p.request.post(
        url + f"/api/game-sessions/{current['id']}/actions",
        headers=HEAD,
        data={"request_id": str(uuid.uuid4()), "version": current["version"], "action": "stop"},
    )
    assert response.ok
    p.clock.fast_forward(1000)
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)


@pytest.mark.smoke
@pytest.mark.parametrize("sound_enabled", [True, False])
def test_christmas_game_celebration_and_sound(dashboard, sound_enabled):
    p = dashboard
    p.emulate_media(reduced_motion="no-preference")
    # Install before prepare reloads the document: the reminder unlock handler
    # creates the shared AudioContext on the very first pointerdown.
    # A constructor replacement after selecting the profile cannot intercept it.
    install_audio_probe(p, reload=False)
    url, _ = prepare(p, christmas="on")
    expect(p.locator("html")).to_have_class("christmas")
    # Verify that the shared context actually comes from our test double.
    # Otherwise a passing mute check could conceal an unobserved native context.
    expect_audio(p, "contexts", 1)
    expect_audio(p, "playbacks", 0)
    fetched = []
    p.on("request", lambda request: fetched.append(request.url))
    # The viewport assertions should not race the 4.6-second auto-dismiss.
    pause_clock(p)
    p.locator('[data-buy-game="splits"]').click()
    p.locator('[data-splits-total="1"]').click()
    p.locator("[data-splits-start]").click()
    expect(p.locator("#game-dialog")).to_be_visible()
    if not sound_enabled:
        p.get_by_role("button", name="Geluid uitzetten").click()
    session = active(p, url)
    for row, number in enumerate(session["board"]["numbers"]):
        p.locator(f'[data-splits-row="{row}"]').click()
        p.locator(f'[data-number-key="{1 - number}"]').click()
        p.get_by_role("button", name="Controleer antwoord").click()
        if row == 0:
            expect(p.locator('[data-splits-row="0"]')).to_have_class("splits-answer solved")
            expect(p.locator("#game-celebration-dialog")).to_have_count(0)
            expect_audio(p, "playbacks", 0)
    modal = assert_fullscreen_celebration(p, "christmas", {"🎅", "🎄", "🎁", "🔔", "❄️", "⭐"})
    assert any(url.endswith("/santa-ho-ho-ho.mp3") for url in fetched) == sound_enabled
    assert not any(url.endswith("/routine-success-6297.mp3") for url in fetched)
    if sound_enabled:
        expect_audio(p, "playbacks", 1)
    else:
        expect_audio(p, "playbacks", 0)
    modal.get_by_role("button", name="Viering sluiten").click()
    expect(modal).to_have_count(0)
    expect(p.locator("#game-done")).to_be_focused()


def test_game_celebration_recordings_decode_in_browser(dashboard):
    recordings = dashboard.evaluate("""async () => {
      const context = new AudioContext();
      try {
        return await Promise.all(['routine-success-6297', 'santa-ho-ho-ho'].map(async name => {
          const response = await fetch(`/static/audio/${name}.mp3`);
          if (!response.ok) throw new Error(`Missing ${name}`);
          const buffer = await context.decodeAudioData(await response.arrayBuffer());
          return {name, duration: buffer.duration, channels: buffer.numberOfChannels};
        }));
      } finally { await context.close(); }
    }""")
    assert len(recordings) == 2
    for recording in recordings:
        assert recording["duration"] > 0 and recording["channels"] > 0, recording


def test_differences_purchase_touch_hint_resume_and_completion(dashboard):
    p = dashboard
    p.set_viewport_size({"width": 1080, "height": 1920})
    p.clock.install()
    url, member = prepare(p)
    p.locator('[data-buy-game="differences"]').click()
    picker = p.locator("#differences-picker")
    assert_lower_half(picker)
    picker.locator("[data-differences-cancel]").click()
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 30
    p.locator('[data-buy-game="differences"]').click()
    picker.locator('[data-difference-count="7"]').click()
    picker.locator("[data-differences-start]").click()
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    initial = active(p, url)
    assert len(initial["board"]["details"]) == 7
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25
    expect(p.locator(".difference-slots span")).to_have_count(7)
    retry = p.locator(".difference-retry")
    expect(retry).to_be_hidden()
    frames = p.locator(".difference-picture")
    for width, height in [(1080, 1920), (1920, 1080), (750, 342), (390, 664)]:
        p.set_viewport_size({"width": width, "height": height})
        assert_lower_half(p.locator("#game-dialog"))
        left, right = [frames.nth(i).bounding_box() for i in range(2)]
        assert abs(left["width"] - right["width"]) <= 1
        assert abs(left["height"] - left["width"]) <= 1
        assert right["x"] + right["width"] <= width
        if width > 520:
            assert left["x"] < right["x"] and left["y"] == right["y"]
            p.locator(".differences-pair").evaluate(
                "pair => pair.scrollIntoView({block: 'center'})"
            )
            expect(frames.nth(0)).to_be_in_viewport(ratio=1)
            expect(frames.nth(1)).to_be_in_viewport(ratio=1)
    p.set_viewport_size({"width": 1920, "height": 1080})
    p.locator(".difference-hint").click()
    expect(p.locator(".difference-marker.hint")).to_have_count(2)
    expect(p.locator(".difference-hint")).to_contain_text("2/3")
    expect(retry).to_be_hidden()
    detail = initial["board"]["details"][0]

    def tap(frame, d):
        expect(p.locator(".differences-pair.ready")).to_be_visible()
        box = frame.bounding_box()
        frame.click(position={"x": box["width"] * d["x"] / 100, "y": box["height"] * d["y"] / 100})

    def uncertain_response(route):
        response = route.fetch()
        assert response.ok
        route.fulfill(status=503, json={"detail": "Tijdelijke verbindingsfout"})

    p.route("**/api/game-sessions/*/actions", uncertain_response)
    tap(frames.nth(1), detail)
    expect(retry).to_be_visible()
    expect(retry).to_be_enabled()
    expect(p.locator(".difference-slots .filled")).to_have_count(0)
    changed = active(p, url)
    assert changed["board"]["found"] == [detail["id"]]
    p.unroute("**/api/game-sessions/*/actions")
    retry.click()
    expect(p.locator(".difference-slots .filled")).to_have_count(1)
    expect(p.locator(".difference-marker.found")).to_have_count(2)
    expect(retry).to_be_hidden()
    assert active(p, url)["version"] == changed["version"]
    with p.expect_response(lambda response: response.url.endswith("/actions")):
        tap(frames.nth(0), detail)
    expect(p.locator(".difference-slots .filled")).to_have_count(1)
    p.reload()
    p.get_by_role("button", name="Spelletjes", exact=True).click()
    p.locator(".game-profiles button").filter(has_text="Alex").click()
    p.get_by_role("button", name="Verder spelen").click()
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    expect(p.locator(".difference-slots .filled")).to_have_count(1)
    resumed = active(p, url)
    assert resumed["board"]["details"] == initial["board"]["details"]
    assert resumed["expires_at"] == initial["expires_at"]
    for i, detail in enumerate(initial["board"]["details"][1:], 2):
        tap(frames.nth(i % 2), detail)
        if i < 7:
            expect(p.locator(".difference-slots .filled")).to_have_count(i)
    expect(
        p.locator('#game-celebration-dialog .routine-celebration[data-variant="differences"]')
    ).to_be_visible()
    p.get_by_role("button", name="Viering sluiten").click()
    p.get_by_role("button", name="Terug naar het dashboard").click()
    p.locator('[data-buy-game="differences"]').click()
    picker.locator("[data-differences-start]").click()
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    second = active(p, url)
    p.route("**/api/game-sessions/*/actions", uncertain_response)
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-error")).to_contain_text("dezelfde zet opnieuw")
    expect(p.locator("#game-dialog")).to_be_visible()
    p.unroute("**/api/game-sessions/*/actions")
    p.get_by_role("button", name="Stoppen", exact=True).click()
    p.get_by_role("button", name="Ja, stoppen", exact=True).click()
    expect(p.locator("#game-dialog")).to_be_hidden()
    expect(p.locator("#game-stop-confirmation")).to_be_hidden()
    expect(p.locator("#game-done")).to_have_count(0)
    assert p.request.get(url + f"/api/game-sessions/{second['id']}").json()["status"] == "stopped"
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 20


@pytest.mark.only_browser("chromium")
@pytest.mark.browser_context_args(has_touch=True, viewport={"width": 1920, "height": 1080})
def test_differences_touch_feedback_and_expired_review(dashboard):
    p = dashboard
    url, member = prepare(p)
    pause_clock(p)
    p.locator('[data-buy-game="differences"]').tap()
    p.locator("[data-differences-start]").tap()
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    frame = p.locator(".difference-picture").first
    initial = active(p, url)
    box = frame.bounding_box()
    # Find a guaranteed miss near a corner, within the picture's rounded edges.
    for x, y in ((2, 2), (98, 2), (2, 98), (98, 98)):
        if all(
            ((x - d["x"]) / max(4.5, d["rx"] + 1.4)) ** 2
            + ((y - d["y"]) / max(4.5, d["ry"] + 1.4)) ** 2
            > 1.1
            for d in initial["board"]["details"]
        ):
            break
    else:
        pytest.fail("No unmodified corner")
    frame.tap(position={"x": box["width"] * x / 100, "y": box["height"] * y / 100})
    expect(p.locator(".difference-mistake")).to_have_count(2)
    expect(p.locator(".difference-slots .filled")).to_have_count(0)
    expect(p.locator(".difference-retry")).to_be_hidden()
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    first = initial["board"]["details"][0]
    frame.tap(
        position={
            "x": box["width"] * first["x"] / 100,
            "y": box["height"] * first["y"] / 100,
        }
    )
    expect(p.locator(".difference-slots .filled")).to_have_count(1)
    p.clock.fast_forward(181_000)
    expect(p.locator(".differences-review")).to_contain_text("1 van de 5")
    expect(p.locator(".differences-pair.ready")).to_be_visible()
    expect(p.locator(".difference-marker.found")).to_have_count(2)
    expect(p.locator(".difference-marker.missed")).to_have_count(8)
    expect(p.locator("#game-celebration-dialog")).to_have_count(0)
    assert p.request.get(url + "/api/state").json()["balances"][member]["available"] == 25


@pytest.mark.smoke
def test_difference_art_changes_each_detail_without_extra_pixels(dashboard):
    from app.games.difference_scenes import SCENES

    # Exercise the actual locally bundled raster art and rendering in the browser.
    failures = []
    for name, scene in SCENES.items():
        result = dashboard.evaluate(
            """async ({name, scene}) => {
                const { picturePair } = await import('/static/js/games/difference-art.js');
                const pixels = canvas => canvas.getContext('2d').getImageData(0,0,1024,1024).data;
                const inside = (x, y, d) =>
                    Math.abs(x/10.24-d.x) <= d.rx+0.3 && Math.abs(y/10.24-d.y) <= d.ry+0.3;
                const stats = (a, b, allowed, checkTint = false) => {
                    let count = 0, outside = 0, artifacts = 0;
                    const tint = checkTint && allowed[0].kind === "tint";
                    for(let y=0;y<1024;y++) for(let x=0;x<1024;x++) {
                        const i=(y*1024+x)*4;
                        // A hue shift blends only within the original RGB range; it
                        // cannot introduce a black/transparent bar or shifted pixel colors.
                        if (b[i+3] !== 255) artifacts++;
                        else if (tint) {
                            const min = Math.min(a[i], a[i+1], a[i+2]);
                            const max = Math.max(a[i], a[i+1], a[i+2]);
                            if (Math.min(b[i], b[i+1], b[i+2]) < min-1 ||
                                Math.max(b[i], b[i+1], b[i+2]) > max+1) artifacts++;
                        }
                        if (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]) < 30) continue;
                        if (allowed.some(d => inside(x, y, d))) count++;
                        else outside++;
                    }
                    return {count, outside, artifacts};
                };
                const [left, right] = await picturePair({scene: name, details: scene.details});
                const original = pixels(left), combined = pixels(right);
                const all = stats(original, combined, scene.details);
                const details = [];
                for (const detail of scene.details) {
                    const [, single] = await picturePair({scene: name, details: [detail]});
                    const isolated = stats(original, pixels(single), [detail], true);
                    // First-match attribution is ambiguous for overlapping regions.
                    // Remove just this detail to measure its own contribution to a full board.
                    const overlaps = scene.details.some(d => d.id !== detail.id &&
                        Math.abs(d.x-detail.x) <= d.rx+detail.rx+0.6 &&
                        Math.abs(d.y-detail.y) <= d.ry+detail.ry+0.6);
                    let contribution;
                    if (overlaps) {
                        const [, without] = await picturePair({
                            scene: name, details: scene.details.filter(d => d.id !== detail.id)
                        });
                        contribution = stats(pixels(without), combined, [detail]);
                    } else {
                        contribution = {count: stats(original, combined, [detail]).count, outside: 0, artifacts: 0};
                    }
                    details.push({id: detail.id, kind: detail.kind, isolated, contribution});
                }
                return {all, details};
            }""",
            {"name": name, "scene": scene},
        )
        if result["all"]["outside"] or result["all"]["artifacts"]:
            failures.append((name, "combined", result["all"]))
        for detail in result["details"]:
            if any(
                detail[mode]["outside"] or detail[mode]["artifacts"] or detail[mode]["count"] < 100
                for mode in ("isolated", "contribution")
            ):
                failures.append((name, detail))
    assert not failures, failures


def test_stop_confirmation_stays_open_until_server_answer_when_clock_expires(dashboard):
    page = dashboard
    url, _ = prepare(page)
    pause_clock(page)
    page.locator('[data-buy-game="maze"]').click()
    dialog = page.locator("#game-dialog")
    confirmation = page.locator("#game-stop-confirmation")
    expect(dialog).to_be_visible()
    session = active(page, url)

    def delayed_stop(route):
        response = route.fetch()
        assert response.ok
        assert response.json()["status"] == "stopped"
        # The client clock passes the deadline while the confirmed stop is in flight.
        page.clock.fast_forward(181_000)
        expect(confirmation).to_be_visible()
        expect(page.locator("#game-done")).to_have_count(0)
        route.fulfill(response=response)

    page.route("**/api/game-sessions/*/actions", delayed_stop)
    dialog.get_by_role("button", name="Stoppen", exact=True).click()
    confirmation.get_by_role("button", name="Ja, stoppen").click()
    expect(dialog).to_be_hidden()
    expect(confirmation).to_be_hidden()
    expect(page.locator("#game-done")).to_have_count(0)
    assert (
        page.request.get(url + f"/api/game-sessions/{session['id']}").json()["status"] == "stopped"
    )

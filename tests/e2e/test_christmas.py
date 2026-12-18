"""Kerstmodus op echte scherminstellingen, klok en routinevoortgang."""

from datetime import datetime, timezone

from conftest import add_member, admin_page, login, save, section
from playwright.sync_api import expect


def test_illustrations_and_bounded_snow_in_automatic_mode(dashboard):
    page = dashboard
    page.set_viewport_size({"width": 1080, "height": 1920})
    page.emulate_media(reduced_motion="no-preference")
    year = datetime.now(timezone.utc).year
    page.clock.set_fixed_time(datetime(year, 12, 24, 10, tzinfo=timezone.utc))
    page.add_init_script("localStorage.setItem('samen-calendar-view', 'three-day')")
    page.reload()
    expect(page.locator("html")).to_have_class("christmas")
    expect(page.locator(".christmas-sprig")).to_be_visible()
    assert "hat.svg" in page.locator(".brandmark").evaluate(
        "el => getComputedStyle(el, '::after').backgroundImage"
    )
    flakes = page.locator(".christmas-sprig i")
    expect(flakes).to_have_count(8)
    assert flakes.last.evaluate("el => getComputedStyle(el).animationIterationCount") == "1"
    page.get_by_role("button", name="Vandaag", exact=True).click()
    for day, artwork in [(24, "star"), (25, "fir"), (26, "bells")]:
        marker = page.locator(f'[data-day="{year}-12-{day}"] strong')
        assert f"{artwork}.svg" in marker.evaluate(
            "el => getComputedStyle(el, '::after').backgroundImage"
        )
    page.emulate_media(reduced_motion="reduce")
    expect(flakes.last).to_have_css("animation-name", "none")
    for width, height in [(1920, 1080), (850, 1024), (761, 1024), (390, 664)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_automatic_season_follows_configured_midnight(dashboard):
    page = dashboard
    page.clock.install(time=datetime(2026, 12, 5, 22, 59, 58, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2026, 12, 5, 22, 59, 59, tzinfo=timezone.utc))
    page.reload()
    expect(page.locator("html")).not_to_have_class("christmas")
    page.clock.run_for(2000)
    expect(page.locator("html")).to_have_class("christmas")
    expect(page.locator("#brand-caption")).to_have_text("Nog 19 nachtjes tot kerst")
    for day, caption in [(24, "Morgen is het kerst!"), (25, "Fijne kerst!"), (26, "Fijne kerst!")]:
        page.clock.set_fixed_time(datetime(2026, 12, day, 12, tzinfo=timezone.utc))
        page.clock.run_for(1000)
        expect(page.locator("#brand-caption")).to_have_text(caption)
    page.clock.set_fixed_time(datetime(2026, 12, 26, 23, 0, 0, tzinfo=timezone.utc))
    page.clock.run_for(1000)
    expect(page.locator("html")).not_to_have_class("christmas")
    expect(page.locator("#brand-caption")).not_to_have_text("Fijne kerst!")


def test_screen_preference_persists_and_memory_unwraps_photos(dashboard):
    page = dashboard
    login(page)
    admin_page(page, "Dit scherm")
    page.get_by_label("Kerstmodus").select_option("off")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("html")).not_to_have_class("christmas")
    expect(page.locator(".christmas-sprig")).to_be_hidden()
    page.reload()
    expect(page.locator("html")).not_to_have_class("christmas")
    expect(page.locator("#admin-page-title")).to_have_text("Dit scherm")
    expect(page.get_by_label("Kerstmodus")).to_have_value("off")
    page.get_by_label("Kerstmodus").select_option("on")
    page.get_by_role("button", name="Opslaan", exact=True).click()
    expect(page.locator("html")).to_have_class("christmas")
    page.reload()
    expect(page.locator("html")).to_have_class("christmas")
    page.get_by_role("button", name="Terug naar dashboard").click()
    # Exercise the existing renderer with the server's hidden/revealed card representation.
    page.evaluate("""async () => {
      const {mount} = await import('/static/js/games/memory.js');
      const root = document.createElement('section');
      root.id = 'memory-fixture'; document.body.append(root);
      mount(root, {cards: [null, null], matched: [], open: [], moves: 0}, () => {
        mount(root, {cards: ['fixture', null], matched: [], open: [0], moves: 1}, () => {});
      });
    }""")
    page.route("**/api/photos/fixture", lambda route: route.fulfill(status=204))
    backs = page.locator("#memory-fixture .memory-back-christmas")
    expect(backs).to_have_count(2)
    expect(backs.first).to_be_visible()
    assert "gift.svg" in backs.first.evaluate("el => getComputedStyle(el).backgroundImage")
    expect(page.locator("#memory-fixture .memory-back-default").first).to_be_hidden()
    page.locator('#memory-fixture [data-card="0"]').click()
    expect(page.locator('#memory-fixture [data-card="0"] img')).to_have_attribute(
        "src", "/api/photos/fixture"
    )
    expect(page.locator("#memory-fixture .memory-back-christmas")).to_have_count(1)


def test_child_tree_tracks_completion_reopening_and_reload(dashboard):
    page = dashboard
    page.add_init_script(
        "localStorage.setItem('samen-screen', JSON.stringify({christmas:'on', dark:true}))"
    )
    page.reload()
    login(page)
    add_member(page)
    section(page, "Routines")
    page.get_by_role("button", name="Nieuwe routine", exact=True).click()
    page.get_by_label("Titel", exact=True).fill("Ochtend")
    page.get_by_label("Alex", exact=True).check()
    page.get_by_label("Titel stap 1").fill("Poetsen")
    page.get_by_role("button", name="Stap toevoegen").click()
    page.get_by_label("Titel stap 2").fill("Aankleden")
    save(page)
    page.get_by_role("button", name="Kindmodus voor Alex").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    expect(page.locator("[data-child-routine-nav]").first).to_be_visible()
    for selector in (
        ".topbar::before",
        ".dashboard-nav",
        "#child-mode-close",
        "[data-child-routine-nav]",
    ):
        assert (
            page.evaluate(
                """selector => {
              const [target, pseudo] = selector.split('::');
              return getComputedStyle(document.querySelector(target), pseudo ? `::${pseudo}` : null)
                .backdropFilter;
            }""",
                selector,
            )
            == "none"
        ), selector
    tree = page.locator(".christmas-tree")
    expect(tree).to_be_visible()
    assert "tree.svg" in tree.evaluate("el => getComputedStyle(el).backgroundImage")
    expect(tree.locator("[data-ornament]")).to_have_count(0)
    page.get_by_role("button", name="Voltooi Poetsen voor Alex").click()
    expect(tree.locator("[data-ornament]")).to_have_count(1)
    expect(tree.locator(".christmas-ornament-new")).to_have_count(1)
    page.reload()
    page.evaluate("""() => {
      window.routineSoundStarts = 0;
      window.defaultChimeStarts = 0;
      window.AudioContext = class {
        state = 'running';
        currentTime = 0;
        destination = {};
        async decodeAudioData(bytes) {
          if (!bytes.byteLength) throw new Error('Empty audio file');
          return {};
        }
        createBufferSource() {
          return {
            connect() { return this; },
            start() { window.routineSoundStarts++; }
          };
        }
        createGain() {
          return {
            gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} },
            connect() { return this; }
          };
        }
        createOscillator() {
          return {
            frequency: { setValueAtTime() {} },
            connect() { return this; },
            start() { window.defaultChimeStarts++; },
            stop() {}
          };
        }
      };
    }""")
    page.get_by_role("button", name="Kindmodus voor Alex").click()
    expect(tree.locator("[data-ornament]")).to_have_count(1)
    expect(tree.locator(".christmas-ornament-new")).to_have_count(0)

    with page.expect_response("**/audio/santa-ho-ho-ho.mp3") as santa_response:
        page.get_by_role("button", name="Voltooi Aankleden voor Alex").click()
    assert santa_response.value.ok
    page.wait_for_function("() => window.routineSoundStarts === 1")
    assert page.evaluate("window.defaultChimeStarts") == 0
    celebration = page.locator('.routine-celebration[data-variant="christmas"]')
    expect(celebration).to_be_visible()
    expect(celebration).to_have_css("backdrop-filter", "none")
    assert set(celebration.locator(".routine-celebration-icon").all_text_contents()) == {
        "🎅",
        "🎄",
        "🎁",
        "🔔",
        "❄️",
        "⭐",
    }
    expect(tree.locator(".christmas-tree-star")).to_be_visible()
    page.get_by_role("button", name="Viering sluiten", exact=True).click()
    expect(page.get_by_role("button", name="Afgerond Poetsen voor Alex")).to_be_disabled()
    page.get_by_role("button", name="Kindmodus sluiten").click()
    section(page, "Routines")
    page.get_by_role("button", name="Heropen Poetsen").click()
    page.get_by_role("button", name="Kindmodus voor Alex").click()
    expect(tree.locator("[data-ornament]")).to_have_count(1)
    expect(tree.locator(".christmas-tree-star")).to_have_count(0)
    for width, height in [(390, 664), (750, 342), (1080, 1920)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.emulate_media(reduced_motion="reduce")
    page.get_by_role("button", name="Voltooi Poetsen voor Alex").click()
    expect(tree.locator(".christmas-tree-star")).to_be_visible()
    assert (
        tree.locator(".christmas-ornament-new").evaluate("el => getComputedStyle(el).animationName")
        == "none"
    )

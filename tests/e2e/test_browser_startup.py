import pytest


@pytest.mark.only_browser("firefox")
def test_firefox_can_start_again_after_closing(launch_browser):
    for _ in range(2):
        with launch_browser(timeout=15_000) as browser:
            page = browser.new_page()
            page.goto("data:text/html,<title>Firefox startup</title>")
            assert page.title() == "Firefox startup"

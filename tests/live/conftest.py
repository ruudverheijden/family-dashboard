"""Fresh production entrypoint and genuine integration accounts for acceptance."""

import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import httpx
import pytest
from network import WeatherGate
from playwright.sync_api import expect


def pytest_addoption(parser):
    parser.addoption("--integration-settings", help="Private JSON with real test-service settings")
    parser.addoption("--live-scope", choices=("weather", "all"), default="all")


@pytest.fixture
def source_settings(request):
    path = request.config.getoption("--integration-settings")
    return json.loads(Path(path).read_text()) if path else {}


@pytest.fixture
def integration_settings(source_settings):
    settings = json.loads(json.dumps(source_settings))
    if os.environ.get("LIVE_SERVICE_NETWORK"):

        def address(url, host):
            value = urlsplit(url)
            return urlunsplit((value.scheme, host, value.path, value.query, value.fragment))

        settings["immich_url"] = address(settings["immich_url"], "immich-server:2283")
        for account in settings.get("caldav", []):
            account["url"] = address(account["url"], "caldav:5232")
            for calendar in account.get("calendars", []):
                calendar["url"] = address(calendar["url"], "caldav:5232")
    elif os.environ.get("LIVE_CONTAINER_IMAGE"):
        settings["immich_url"] = settings.get("immich_url", "").replace(
            "127.0.0.1", "host.docker.internal"
        )
        for account in settings.get("caldav", []):
            account["url"] = account["url"].replace("127.0.0.1", "host.docker.internal")
            for calendar in account.get("calendars", []):
                calendar["url"] = calendar["url"].replace("127.0.0.1", "host.docker.internal")
    return settings


@pytest.fixture
def weather_gate(source_settings):
    urls = [source_settings.get("immich_url", "")] + [
        a["url"] for a in source_settings.get("caldav", [])
    ]
    gate = WeatherGate(urlsplit(url).hostname for url in urls if url)
    try:
        yield gate
    finally:
        gate.close()


@pytest.fixture
def live_app(tmp_path, weather_gate):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    password = secrets.token_urlsafe(24)
    env = dict(
        os.environ,
        DATA_DIR=str(tmp_path / "data"),
        CACHE_DIR=str(tmp_path / "cache"),
        ADMIN_PASSWORD=password,
        COOKIE_SECURE="false",
        PYTHON_DOTENV_DISABLED="1",
        HTTPS_PROXY=f"http://127.0.0.1:{weather_gate.server_address[1]}",
        https_proxy=f"http://127.0.0.1:{weather_gate.server_address[1]}",
        NO_PROXY="127.0.0.1,localhost",
        no_proxy="127.0.0.1,localhost",
    )
    compose = None
    if os.environ.get("LIVE_CONTAINER_IMAGE"):
        compose_file = tmp_path / "compose.yaml"
        template = Path("compose.yaml").read_text()
        template = template.replace('"${PORT:-8080}:8080"', '"127.0.0.1:${PORT:-8080}:8080"')
        template = template.replace(
            "      DATA_DIR: /data",
            """      PYTHON_DOTENV_DISABLED: "1"
      HTTPS_PROXY: ${HTTPS_PROXY}
      NO_PROXY: localhost,127.0.0.1,host.docker.internal,caldav,immich-server
      DATA_DIR: /data""",
        )
        template = template.replace(
            "    restart: unless-stopped",
            """    extra_hosts:
      - host.docker.internal:host-gateway
    restart: unless-stopped""",
        )
        if os.environ.get("LIVE_SERVICE_NETWORK"):
            template = template.replace(
                "    restart: unless-stopped",
                "    networks: [default, integrations]\n    restart: unless-stopped",
            )
            template += (
                "\nnetworks:\n  integrations:\n    external: true\n    name: "
                + os.environ["LIVE_SERVICE_NETWORK"]
                + "\n"
            )
        compose_file.write_text(template)
        empty_env = tmp_path / "empty.env"
        empty_env.touch()
        env.update(
            DASHBOARD_IMAGE=os.environ["LIVE_CONTAINER_IMAGE"],
            PORT=str(port),
            HTTPS_PROXY=f"http://host.docker.internal:{weather_gate.server_address[1]}",
        )
        # Never inherit production host paths or volume names.
        env.pop("DATA_VOLUME", None)
        env.pop("CACHE_VOLUME", None)
        compose = [
            "docker",
            "compose",
            "--env-file",
            str(empty_env),
            "-f",
            str(compose_file),
            "-p",
            "fd-live-" + secrets.token_hex(6),
        ]
        command = [*compose, "up", "-d", "--pull", "never", "--wait"]
    else:
        command = [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--workers",
            "1",
            "--no-access-log",
        ]
    with (tmp_path / "server.log").open("w") as log:
        process = None
        try:
            if compose:
                subprocess.run(command, env=env, stdout=log, stderr=log, check=True, timeout=120)
            else:
                process = subprocess.Popen(command, env=env, stdout=log, stderr=log)
            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}",
                trust_env=False,
                headers={"X-Family-Request": "1"},
                timeout=90,
            ) as api:

                def ready():
                    for _ in range(600):
                        if process is not None and process.poll() is not None:
                            pytest.fail("Live server exited during startup. Inspect server.log.")
                        try:
                            if api.get("/api/health", timeout=1).is_success:
                                break
                        except httpx.TransportError:
                            pass
                        time.sleep(0.1)
                    else:
                        pytest.fail("Live server startup timed out")
                    assert api.post("/api/login", json={"password": password}).is_success

                def restart():
                    nonlocal process
                    if compose:
                        subprocess.run(
                            [*compose, "restart", "dashboard"],
                            env=env,
                            stdout=log,
                            stderr=log,
                            check=True,
                            timeout=60,
                        )
                    else:
                        process.terminate()
                        process.wait(timeout=10)
                        process = subprocess.Popen(command, env=env, stdout=log, stderr=log)
                    ready()

                ready()
                yield api, password, restart
        finally:
            if process is not None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            if compose:
                subprocess.run(
                    [*compose, "down", "--volumes"],
                    env=env,
                    stdout=log,
                    stderr=log,
                    check=True,
                    timeout=60,
                )


@pytest.fixture
def live_page(page, live_app):
    api, password, _ = live_app
    page.goto(str(api.base_url))
    page.get_by_role("button", name="Beheerinstellingen", exact=True).click()
    page.get_by_label("Beheerwachtwoord").fill(password)
    page.get_by_role("button", name="Ontgrendelen").click()
    expect(page.get_by_role("heading", name="Ons dashboard instellen")).to_be_visible()
    return page

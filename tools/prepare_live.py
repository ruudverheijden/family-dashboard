"""Provision isolated genuine integration services and private test accounts."""

import argparse
import json
import os
import re
import secrets
import socket
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import caldav
import httpx

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / ".local-test"


def save(name, value):
    path = PRIVATE / name
    path.write_text(json.dumps(value, indent=2) + "\n")
    path.chmod(0o600)


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def compose_environment():
    environment = dict(os.environ)
    for key in (
        "COMPOSE_PROJECT_NAME",
        "COMPOSE_FILE",
        "IMMICH_VERSION",
        "DB_PASSWORD",
        "DB_USERNAME",
        "DB_DATABASE_NAME",
        "UPLOAD_LOCATION",
        "DB_DATA_LOCATION",
    ):
        environment.pop(key, None)
    return environment


def wait_for(url):
    for _ in range(180):
        try:
            if httpx.get(url, timeout=3, trust_env=False).status_code < 500:
                return
        except httpx.TransportError:
            pass
        time.sleep(2)
    raise RuntimeError("Test service did not become ready")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--start", action="store_true", help="Start containers and complete onboarding"
    )
    args = parser.parse_args()
    os.umask(0o077)
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    account_file = PRIVATE / "accounts.json"
    if account_file.exists():
        accounts = json.loads(account_file.read_text())
    else:
        accounts = {
            "password": secrets.token_urlsafe(32),
            "db_password": secrets.token_urlsafe(32),
            "caldav_port": port(),
            "immich_port": port(),
            "ha_port": port(),
            "calendar_id": str(uuid4()),
        }
        save("accounts.json", accounts)
    compose = PRIVATE / "compose.yaml"
    if not compose.exists():
        with httpx.Client(follow_redirects=True, timeout=60) as remote:
            release = remote.get("https://api.github.com/repos/immich-app/immich/releases/latest")
            release.raise_for_status()
            version = release.json()["tag_name"]
            response = remote.get(
                f"https://github.com/immich-app/immich/releases/download/{version}/docker-compose.yml"
            )
            response.raise_for_status()
        template = re.sub(r"^    container_name:.*\n", "", response.text, flags=re.MULTILINE)
        template = template.replace("name: immich", "name: family-dashboard-live-services")
        template = template.replace("'2283:2283'", f"'127.0.0.1:{accounts['immich_port']}:2283'")
        compose.write_text(template)
        (PRIVATE / ".env").write_text(
            f"IMMICH_VERSION={version}\nDB_PASSWORD={accounts['db_password']}\n"
            "DB_USERNAME=postgres\nDB_DATABASE_NAME=immich\nUPLOAD_LOCATION=immich-upload\n"
            "DB_DATA_LOCATION=immich-db\n"
        )
        # Named volumes stay entirely inside the dedicated Compose project.
        with compose.open("a") as output:
            output.write("\n  immich-upload:\n  immich-db:\n")
        (PRIVATE / "services.yaml").write_text(f"""services:
  caldav:
    image: ghcr.io/kozea/radicale:latest
    command: ["--config", "/config/config"]
    ports: ["127.0.0.1:{accounts["caldav_port"]}:5232"]
    volumes:
      - ./radicale:/config:ro
      - caldav-data:/var/lib/radicale
  home-assistant:
    image: ghcr.io/home-assistant/home-assistant:stable
    ports: ["127.0.0.1:{accounts["ha_port"]}:8123"]
    volumes:
      - ./ha:/config
volumes:
  caldav-data:
""")
        radicale = PRIVATE / "radicale"
        radicale.mkdir(mode=0o755)
        (radicale / "config").write_text(
            "[server]\nhosts = 0.0.0.0:5232\n[auth]\ntype = htpasswd\n"
            "htpasswd_filename = /config/users\nhtpasswd_encryption = plain\n"
            "[storage]\nfilesystem_folder = /var/lib/radicale/collections\n"
        )
        (radicale / "users").write_text("acceptance:" + accounts["password"] + "\n")
        # The unprivileged Radicale user must read its bind-mounted credentials.
        for path in radicale.iterdir():
            path.chmod(0o644)
        ha = PRIVATE / "ha"
        ha.mkdir()
        (ha / "configuration.yaml").write_text(
            "default_config:\nhttp:\n  use_x_frame_options: false\n"
            "input_boolean:\n  acceptance:\n    name: Live acceptatie\n"
        )
    services_file = PRIVATE / "services.yaml"
    services = services_file.read_text()
    if "restart: unless-stopped" not in services:
        services = services.replace("    image:", "    restart: unless-stopped\n    image:")
        services_file.write_text(services)
    base = [
        "docker",
        "compose",
        "--env-file",
        str(PRIVATE / ".env"),
        "-f",
        str(compose),
        "-f",
        str(PRIVATE / "services.yaml"),
    ]
    if not args.start:
        print("Private accounts and service configuration prepared in .local-test/")
        return
    subprocess.run(
        [*base, "up", "-d", "immich-server", "redis", "database", "caldav", "home-assistant"],
        check=True,
        env=compose_environment(),
    )
    settings_file = PRIVATE / "settings.json"
    settings = json.loads(settings_file.read_text()) if settings_file.exists() else {}
    cal_url = f"http://127.0.0.1:{accounts['caldav_port']}"
    wait_for(cal_url)
    with caldav.DAVClient(
        url=cal_url, username="acceptance", password=accounts["password"]
    ) as client:
        principal = client.principal()
        calendars = principal.calendars()
        calendar = next(
            (c for c in calendars if c.url.path.rstrip("/").endswith(accounts["calendar_id"])), None
        )
        if calendar is None:
            calendar = principal.make_calendar(
                name="Live acceptatie", cal_id=accounts["calendar_id"]
            )
        now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        calendar.save_event(
            f"BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Samen//Acceptatie//NL\nBEGIN:VEVENT\nUID:live-acceptance\nDTSTART:{now:%Y%m%dT%H%M%SZ}\nDTEND:{now + timedelta(hours=1):%Y%m%dT%H%M%SZ}\nSUMMARY:Live acceptatie\nEND:VEVENT\nEND:VCALENDAR"
        )
        settings["caldav"] = [
            {
                "id": accounts["calendar_id"],
                "url": cal_url,
                "username": "acceptance",
                "password": accounts["password"],
                "calendars": [{"url": str(calendar.url), "name": "Live acceptatie", "member": ""}],
            }
        ]
    save("settings.json", settings)
    setup_immich(accounts, settings)
    save("settings.json", settings)
    setup_ha(accounts, settings)
    save("settings.json", settings)
    print("Real integration services ready. Private settings saved in .local-test/settings.json")


def setup_immich(accounts, settings):
    url = f"http://127.0.0.1:{accounts['immich_port']}"
    wait_for(url + "/api/server/ping")
    with httpx.Client(base_url=url + "/api", timeout=60, trust_env=False) as api:
        if not settings.get("immich_key"):
            response = api.post(
                "/auth/admin-sign-up",
                json={
                    "email": "acceptance@example.invalid",
                    "password": accounts["password"],
                    "name": "Live acceptatie",
                },
            )
            assert response.status_code in (201, 400), "Immich onboarding failed"
            login = api.post(
                "/auth/login",
                json={"email": "acceptance@example.invalid", "password": accounts["password"]},
            )
            login.raise_for_status()
            api.headers["Authorization"] = "Bearer " + login.json()["accessToken"]
            key = api.post(
                "/api-keys", json={"name": "Samen live acceptance", "permissions": ["all"]}
            )
            key.raise_for_status()
            settings["immich_key"] = key.json()["secret"]
            settings["immich_url"] = url
            save("settings.json", settings)
        api.headers["x-api-key"] = settings["immich_key"]
        if not settings.get("albums"):
            album = api.post("/albums", json={"albumName": "Live acceptatie"})
            album.raise_for_status()
            settings["albums"] = [album.json()["id"]]
            save("settings.json", settings)
        album_id = settings["albums"][0]
        current = api.get("/albums/" + album_id)
        current.raise_for_status()
        if current.json().get("assetCount", len(current.json().get("assets", []))) >= 6:
            return
        ids = []
        with httpx.Client(follow_redirects=True, timeout=60) as remote:
            for photo_id in (10, 20, 30, 40, 50, 60):
                photo = remote.get(f"https://picsum.photos/id/{photo_id}/600/400")
                photo.raise_for_status()
                now = datetime.now(timezone.utc).isoformat()
                asset = api.post(
                    "/assets",
                    data={
                        "deviceAssetId": f"picsum-{photo_id}",
                        "deviceId": "samen-live",
                        "fileCreatedAt": now,
                        "fileModifiedAt": now,
                    },
                    files={"assetData": (f"photo-{photo_id}.jpg", photo.content, "image/jpeg")},
                )
                asset.raise_for_status()
                ids.append(asset.json()["id"])
        result = api.put(f"/albums/{album_id}/assets", json={"ids": ids})
        result.raise_for_status()


def ha_command(url, token, command):
    script = r"""
let input = '';
process.stdin.on('data', chunk => input += chunk);
process.stdin.on('end', () => {
  const {url, token, command} = JSON.parse(input);
  const socket = new WebSocket(url.replace('http', 'ws') + '/api/websocket');
  const timer = setTimeout(() => { socket.close(); process.exit(1); }, 20000);
  socket.onmessage = ({data}) => {
    const message = JSON.parse(data);
    if (message.type === 'auth_required') socket.send(JSON.stringify({type: 'auth', access_token: token}));
    if (message.type === 'auth_ok') socket.send(JSON.stringify({id: 1, ...command}));
    if (message.type === 'auth_invalid') process.exit(1);
    if (message.id === 1) {
      process.stdout.write(JSON.stringify(message));
      clearTimeout(timer);
      socket.close();
    }
  };
});
"""
    result = subprocess.run(
        ["node", "-e", script],
        input=json.dumps({"url": url, "token": token, "command": command}),
        text=True,
        capture_output=True,
        check=True,
        timeout=30,
    )
    response = json.loads(result.stdout)
    if not response["success"]:
        save("ha-configuration-error.json", response.get("error", {}))
        raise RuntimeError("Home Assistant HTTP configuration failed. See private diagnostic file.")
    return response["result"]


def setup_ha(accounts, settings):
    url = f"http://127.0.0.1:{accounts['ha_port']}"
    wait_for(url + "/api/onboarding")
    with httpx.Client(base_url=url, trust_env=False, timeout=60) as api:
        client_id = url + "/"
        token_file = PRIVATE / "ha-tokens.json"
        if not token_file.exists() and settings.get("ha_browser_state"):
            state = json.loads(Path(settings["ha_browser_state"]).read_text())
            stored = next(
                item["value"]
                for origin in state["origins"]
                for item in origin["localStorage"]
                if item["name"] == "hassTokens"
            )
            save("ha-tokens.json", json.loads(stored))
        if token_file.exists():
            previous = json.loads(token_file.read_text())
            token = api.post(
                "/auth/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": previous["refresh_token"],
                    "client_id": client_id,
                },
            )
            token.raise_for_status()
            tokens = previous | token.json()
        else:
            result = api.post(
                "/api/onboarding/users",
                json={
                    "name": "Live acceptatie",
                    "username": "acceptance",
                    "password": accounts["password"],
                    "client_id": client_id,
                    "language": "nl",
                },
            )
            result.raise_for_status()
            token = api.post(
                "/auth/token",
                data={
                    "grant_type": "authorization_code",
                    "code": result.json()["auth_code"],
                    "client_id": client_id,
                },
            )
            token.raise_for_status()
            tokens = token.json()
        tokens.update(
            hassUrl=url,
            clientId=client_id,
            expires=int(time.time() * 1000) + tokens["expires_in"] * 1000,
        )
        save("ha-tokens.json", tokens)
        api.headers["Authorization"] = "Bearer " + tokens["access_token"]
        for step, body in (
            ("core_config", {}),
            ("analytics", {}),
            ("integration", {"client_id": client_id, "redirect_uri": url + "/"}),
        ):
            status = api.get("/api/onboarding")
            if status.status_code == 404 or any(
                s["step"] == step and s["done"] for s in status.json()
            ):
                continue
            completed = api.post("/api/onboarding/" + step, json=body)
            completed.raise_for_status()
        # Current HA stores HTTP settings separately after its initial YAML migration.
        if api.get("/lovelace/0").headers.get("x-frame-options"):
            config = ha_command(url, tokens["access_token"], {"type": "http/config"})
            value = (config["pending"] or config["stable"] or config["default"]) | {
                "use_x_frame_options": False
            }
            for metadata in ("created_at", "error", "error_message"):
                value.pop(metadata, None)
            ha_command(
                url, tokens["access_token"], {"type": "http/config/configure", "config": value}
            )
            for _ in range(90):
                time.sleep(2)
                try:
                    response = api.get("/lovelace/0")
                    if response.is_success and not response.headers.get("x-frame-options"):
                        break
                except httpx.TransportError:
                    pass
            else:
                raise RuntimeError("HA did not enable embedding for the isolated test dashboard")
            ha_command(url, tokens["access_token"], {"type": "http/config/promote"})
        state = {
            "cookies": [],
            "origins": [
                {
                    "origin": url,
                    "localStorage": [{"name": "hassTokens", "value": json.dumps(tokens)}],
                }
            ],
        }
        save("ha-browser.json", state)
        settings.update(
            ha_url=url,
            ha_dashboard="/lovelace/0",
            ha_browser_state=str(PRIVATE / "ha-browser.json"),
        )


if __name__ == "__main__":
    main()

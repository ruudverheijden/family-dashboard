"""Run repository checks and real-service acceptance on macOS or Linux."""

import argparse
import json
import os
import runpy
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--container", action="store_true", help="Build and test the current app using Compose"
    )
    parser.add_argument("--scope", choices=("weather", "all"), default="all")
    parser.add_argument(
        "--settings", type=Path, help="Private JSON containing test-service settings"
    )
    parser.add_argument(
        "--live-only", action="store_true", help="Run only the live acceptance suite"
    )
    parser.add_argument("--browser", action="append", choices=("chromium", "firefox", "webkit"))
    parser.add_argument("--output", type=Path, default=Path("test-results/local"))
    args = parser.parse_args()
    version = runpy.run_path("app/version.py")["VERSION"]
    provision = args.scope == "all" and args.settings is None
    if args.settings is None and (provision or Path(".local-test/settings.json").exists()):
        args.settings = Path(".local-test/settings.json")
    args.output.mkdir(parents=True, exist_ok=True)
    browsers = args.browser or ["chromium", "firefox", "webkit"]
    python = sys.executable
    commands = []
    if not args.live_only:
        commands = [
            [python, "-m", "pytest", "-q", "--junitxml=" + str(args.output / "backend.xml")],
            [python, "-m", "ruff", "check", "."],
            [python, "-m", "ruff", "format", "--check", "."],
            [python, "tools/format_css.py", "--check"],
            ["npm", "ci", "--ignore-scripts"],
            ["npm", "run", "format:check"],
            ["node", "--check", "app/static/app.js"],
            ["node", "--experimental-vm-modules", "tools/check_frontend.mjs"],
        ]
        for browser in browsers:
            commands.append(
                [
                    python,
                    "-m",
                    "pytest",
                    "tests/e2e",
                    "-q",
                    "--browser",
                    browser,
                    "--junitxml=" + str(args.output / f"regressions-{browser}.xml"),
                ]
            )
    if args.container:
        commands.append(["docker", "build", "-t", "family-dashboard:acceptance", "."])
    for browser in browsers:
        live = [
            python,
            "-m",
            "pytest",
            "tests/live",
            "-q",
            "--tb=line",
            "--browser",
            browser,
            "--live-scope",
            args.scope,
            "--junitxml=" + str(args.output / f"live-{browser}.xml"),
        ]
        if args.settings:
            live += ["--integration-settings", str(args.settings.resolve())]
        commands.append(live)
    if provision:
        commands.insert(0, [python, "tools/prepare_live.py", "--start"])
    env = dict(os.environ)
    if args.container:
        env["LIVE_CONTAINER_IMAGE"] = "family-dashboard:acceptance"
        if args.settings and args.settings.resolve().parent == Path(".local-test").resolve():
            env["LIVE_SERVICE_NETWORK"] = "family-dashboard-live-services_default"
    results = []
    try:
        for command in commands:
            print("Running " + " ".join(command[:5]), flush=True)
            try:
                code = subprocess.run(command, check=False, env=env).returncode
            except OSError:
                code = 127
            except KeyboardInterrupt:
                code = 130
            results.append({"command": command, "returncode": code})
            prerequisite = command[:2] == ["docker", "build"] or command[1:2] == [
                "tools/prepare_live.py"
            ]
            if code == 130 or (code and prerequisite):
                break
    finally:
        (args.output / "summary.json").write_text(
            json.dumps(
                {
                    "completed": len(results) == len(commands)
                    and all(r["returncode"] == 0 for r in results),
                    "app_version": version,
                    "scope": args.scope,
                    "browsers": args.browser or ["chromium", "firefox", "webkit"],
                    "results": results,
                },
                indent=2,
            )
            + "\n"
        )
    return int(any(r["returncode"] for r in results))


if __name__ == "__main__":
    raise SystemExit(main())

"""Run repository checks, browser regressions and optional live acceptance."""

import argparse
import json
import os
import runpy
import subprocess
import sys
from pathlib import Path
from time import perf_counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--container", action="store_true", help="Build and test the current app using Compose"
    )
    parser.add_argument("--scope", choices=("weather", "all"), default="all")
    parser.add_argument(
        "--settings", type=Path, help="Private JSON containing test-service settings"
    )
    suites = parser.add_mutually_exclusive_group()
    suites.add_argument(
        "--live-only", action="store_true", help="Run only the live acceptance suite"
    )
    suites.add_argument(
        "--browser-only", action="store_true", help="Run browser regressions without test services"
    )
    suites.add_argument("--no-browser", action="store_true", help="Run local code checks only")
    suites.add_argument(
        "--with-live", action="store_true", help="Also run the live acceptance suite"
    )
    parser.add_argument(
        "--full-browser", action="store_true", help="Run all browser cases for the selected engines"
    )
    engines = parser.add_mutually_exclusive_group()
    engines.add_argument("--browser", action="append", choices=("chromium", "firefox", "webkit"))
    engines.add_argument(
        "--all-browsers", action="store_true", help="Use the full CI browser matrix"
    )
    engines.add_argument(
        "--chrome", action="store_true", help="Use locally installed Google Chrome"
    )
    parser.add_argument("--output", type=Path, default=Path("test-results/local"))
    args = parser.parse_args()
    run_live = (
        args.live_only
        or args.with_live
        or args.container
        or args.scope != "all"
        or args.settings is not None
    )
    if (args.browser_only or args.no_browser) and run_live:
        parser.error("--browser-only/--no-browser cannot be combined with live acceptance options")
    if args.no_browser and (args.browser or args.chrome or args.all_browsers or args.full_browser):
        parser.error("--no-browser cannot be combined with browser selection options")
    version = runpy.run_path("app/version.py")["VERSION"]
    live_settings = Path(".local-test/settings.json")
    provision = run_live and args.scope == "all" and args.settings is None
    if run_live and args.settings is None and (provision or live_settings.exists()):
        args.settings = live_settings
    args.output.mkdir(parents=True, exist_ok=True)
    browsers = (
        ["chromium", "firefox", "webkit"] if args.all_browsers else args.browser or ["chromium"]
    )
    channel = ["--browser-channel", "chrome"] if args.chrome else []
    browser_selection = [] if args.full_browser or args.all_browsers else ["-m", "smoke"]
    python = sys.executable
    commands = []
    if not (args.live_only or args.browser_only):
        commands = [
            [python, "tools/release_version.py"],
            [
                python,
                "-m",
                "pytest",
                "-q",
                "--tb=line",
                "--junitxml=" + str(args.output / "backend.xml"),
            ],
            [python, "-m", "ruff", "check", "."],
            [python, "-m", "ruff", "format", "--check", "."],
            [python, "tools/format_css.py", "--check"],
            ["npm", "run", "format:check"],
            [
                "node",
                "--test",
                "--test-reporter=dot",
                *map(str, sorted(Path("tests/frontend").glob("*.test.mjs"))),
            ],
            ["node", "--check", "app/static/app.js"],
            ["node", "--experimental-vm-modules", "tools/check_frontend.mjs"],
        ]
    if not args.live_only and not args.no_browser:
        for browser in browsers:
            commands.append(
                [
                    python,
                    "-m",
                    "pytest",
                    "tests/e2e",
                    "-q",
                    "--tb=line",
                    "-x",
                    *browser_selection,
                    "--browser",
                    browser,
                    *channel,
                    "--tracing=retain-on-failure",
                    "--screenshot=only-on-failure",
                    "--output=" + str(args.output / f"playwright-{browser}"),
                    "--junitxml=" + str(args.output / f"regressions-{browser}.xml"),
                ]
            )
    if args.container:
        commands.append(["docker", "build", "-t", "family-dashboard:acceptance", "."])
    if provision:
        commands.append([python, "tools/prepare_live.py", "--start"])
    live_browsers = browsers if run_live else []
    for browser in live_browsers:
        live = [
            python,
            "-m",
            "pytest",
            "tests/live",
            "-q",
            "--tb=line",
            "--browser",
            browser,
            *channel,
            "--live-scope",
            args.scope,
            "--junitxml=" + str(args.output / f"live-{browser}.xml"),
        ]
        if args.settings:
            live += ["--integration-settings", str(args.settings.resolve())]
        commands.append(live)
    env = dict(os.environ)
    if args.container:
        env["LIVE_CONTAINER_IMAGE"] = "family-dashboard:acceptance"
        if args.settings and args.settings.resolve().parent == Path(".local-test").resolve():
            env["LIVE_SERVICE_NETWORK"] = "family-dashboard-live-services_default"
    results = []
    started = perf_counter()
    try:
        for command in commands:
            print("Running " + " ".join(command[:5]), flush=True)
            step_started = perf_counter()
            try:
                code = subprocess.run(command, check=False, env=env).returncode
            except OSError as error:
                print(error, file=sys.stderr)
                code = 127
            except KeyboardInterrupt:
                code = 130
            results.append(
                {
                    "command": command,
                    "returncode": code,
                    "seconds": round(perf_counter() - step_started, 3),
                }
            )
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
                    "browsers": [] if args.no_browser else browsers,
                    "browser_suite": None
                    if args.live_only or args.no_browser
                    else ("smoke" if browser_selection else "full"),
                    "live": run_live,
                    "browser_channel": "chrome" if args.chrome else None,
                    "seconds": round(perf_counter() - started, 3),
                    "results": results,
                },
                indent=2,
            )
            + "\n"
        )
    return int(any(r["returncode"] for r in results))


if __name__ == "__main__":
    raise SystemExit(main())

"""Select the CI scope from trusted Git refs and changed files; never publish from a PR."""

import argparse
import os
import re
import subprocess
from pathlib import Path

from tools.release_version import checked_version, read_version, version_tuple

# Shared code and unknown app/test changes deliberately require full Chromium.
TARGETS = {
    "app/static/js/games/": ("test_games", "test_dashboard"),
    "app/games/": ("test_games",),
    "app/services/games.py": ("test_games",),
    "tests/test_games.py": ("test_games",),
    "app/static/images/differences/": ("test_games",),
    "app/static/audio/orchestra/": ("test_games",),
    "app/static/js/timers.js": ("test_timers", "test_dashboard"),
    "app/static/js/timer-state.js": ("test_timers",),
    "app/static/js/reminders.js": ("test_reminders", "test_timers"),
    "app/static/js/countdown.js": ("test_reminders", "test_timers"),
    "app/static/js/celebrations.js": ("test_games", "test_christmas", "test_dashboard"),
    "app/static/js/christmas.js": ("test_christmas", "test_games", "test_dashboard"),
    "app/static/js/weather.js": ("test_weather", "test_wall"),
    "app/integrations/weather.py": ("test_weather",),
    "app/static/js/photos.js": ("test_wall", "test_immich_permissions", "test_games"),
    "app/static/js/wall.js": ("test_wall", "test_clock_popup", "test_dashboard"),
    "app/static/js/backups.js": ("test_backups", "test_admin_navigation"),
}


def browser_selection(paths):
    tests = {"smoke"}
    for path in paths:
        match = re.fullmatch(r"tests/e2e/(test_[a-z_]+)\.py", path)
        if match:
            tests.add(match[1])
            continue
        for prefix, cases in TARGETS.items():
            if path == prefix or (prefix.endswith("/") and path.startswith(prefix)):
                tests.update(cases)
                break
        else:
            if path.startswith(("docs/", ".agents/")) or path in ("README.md", "AGENTS.md"):
                continue
            # A change in the workflow, CSS, shared UI, backend API or an unknown test
            # can cross feature boundaries. Do not silently downgrade coverage.
            return ""
    return " or ".join(sorted(tests))


def release_intent(event, ref, version, previous_version=None, requested=""):
    if event == "pull_request":
        return False
    candidate = re.fullmatch(r"refs/heads/release/v(\d+\.\d+\.\d+)", ref)
    if ref.startswith("refs/heads/release/") and not candidate:
        raise ValueError("Use release/vX.Y.Z for a release candidate")
    if requested and (event != "workflow_dispatch" or not (candidate or ref == "refs/heads/main")):
        raise ValueError("A manual release must select main or release/vX.Y.Z")
    if requested and requested != version:
        raise ValueError("Requested version does not match the selected commit")
    if candidate and candidate[1] != version:
        raise ValueError("Candidate name does not match app/version.py")
    if candidate:
        return event == "push" or bool(requested)
    if ref == "refs/heads/main" and event == "push":
        if previous_version is None:
            raise ValueError("Cannot determine the previous version on main")
        if version_tuple(version) < version_tuple(previous_version):
            raise ValueError("Version on main must not decrease")
        return version != previous_version
    return bool(requested)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--before", default="")
    parser.add_argument("--base", default="")
    parser.add_argument("--requested", default="")
    args = parser.parse_args()
    version = checked_version(Path.cwd())
    previous = None
    if args.event == "push" and args.ref == "refs/heads/main":
        previous = read_version(git("show", f"{args.before}:app/version.py"))
    publish = release_intent(args.event, args.ref, version, previous, args.requested)
    full = publish or args.event == "workflow_dispatch"
    # Compare feature branches to main so a second commit still tests the entire change.
    selection = ""
    if not full:
        if args.event == "pull_request":
            base = args.base
        elif args.ref == "refs/heads/main":
            base = args.before
        else:
            base = git("merge-base", "HEAD", "origin/main")
        paths = git("diff", "--name-only", base, "HEAD").splitlines()
        selection = browser_selection(paths)
    outputs = {
        "version": version,
        "publish": str(publish).lower(),
        "full": str(full).lower(),
        "selection": selection,
    }
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        for key, value in outputs.items():
            print(f"{key}={value}", file=output)
    print(
        f"Version {version}; publish={publish}; full matrix={full}; selection={selection or 'all'}"
    )


if __name__ == "__main__":
    main()

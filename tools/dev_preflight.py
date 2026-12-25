"""Inspect the local checkout and optionally probe browser/port access once."""

import argparse
import json
import os
import shutil
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Probe Chromium and local HTTP port")
    args = parser.parse_args()
    git_dir = git("rev-parse", "--absolute-git-dir")
    common_dir = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    report = {
        "branch": git("branch", "--show-current"),
        "head": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain")),
        "git_write_access": all(os.access(path, os.W_OK) for path in (git_dir, common_dir)),
        "gh_available": shutil.which("gh") is not None,
        "browser": "not requested",
    }
    if args.browser:
        # No real dashboard/configuration, no real data, no lingering server.
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import socket; from playwright.sync_api import sync_playwright; "
                    "s=socket.socket(); s.bind(('127.0.0.1',0)); s.close(); "
                    "p=sync_playwright().start(); b=p.chromium.launch(); b.close(); p.stop()",
                ],
                capture_output=True,
                text=True,
                timeout=25,
            )
            report["browser"] = "available" if result.returncode == 0 else "blocked or unavailable"
        except (OSError, subprocess.TimeoutExpired):
            report["browser"] = "blocked or unavailable"
    print(json.dumps(report, indent=2))
    return 2 if args.browser and report["browser"] != "available" else 0


if __name__ == "__main__":
    raise SystemExit(main())

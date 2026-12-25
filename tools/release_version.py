"""Maintain app/version.py as the version source and derive the Docker label."""

import argparse
import re
from pathlib import Path

VERSION_LINE = re.compile(r'^VERSION = "(\d+\.\d+\.\d+)"$', re.MULTILINE)
LABEL_LINE = re.compile(
    r'^LABEL org\.opencontainers\.image\.version="(\d+\.\d+\.\d+)"$', re.MULTILINE
)


def version_tuple(value):
    if not re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", value):
        raise ValueError(f"Invalid release version: {value}")
    return tuple(map(int, value.split(".")))


def read_version(source):
    matches = VERSION_LINE.findall(source)
    if len(matches) != 1:
        raise ValueError("Exactly one VERSION assignment required")
    version_tuple(matches[0])
    return matches[0]


def checked_version(root):
    version = read_version((root / "app/version.py").read_text())
    labels = LABEL_LINE.findall((root / "Dockerfile").read_text())
    if labels != [version]:
        raise ValueError("Docker label does not match app/version.py")
    return version


def bump(root, target):
    current = checked_version(root)
    major, minor, patch = version_tuple(current)
    target = {
        "major": f"{major + 1}.0.0",
        "minor": f"{major}.{minor + 1}.0",
        "patch": f"{major}.{minor}.{patch + 1}",
    }.get(target, target)
    if version_tuple(target) < version_tuple(current):
        raise ValueError("Version must not decrease")
    if target != current:
        source = root / "app/version.py"
        docker = root / "Dockerfile"
        source.write_text(VERSION_LINE.sub(f'VERSION = "{target}"', source.read_text()))
        docker.write_text(
            LABEL_LINE.sub(f'LABEL org.opencontainers.image.version="{target}"', docker.read_text())
        )
    return checked_version(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="patch, minor, major or X.Y.Z; omit to check")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        print(bump(root, args.target) if args.target else checked_version(root))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

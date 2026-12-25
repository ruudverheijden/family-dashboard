"""Fast-forward the tested release commit and create its immutable tag; never force push."""

import argparse
import subprocess
from pathlib import Path

from tools.release_version import checked_version, read_version, version_tuple


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def validate_promotion(version, main_version, head, tag_commit, tags):
    if version_tuple(version) < version_tuple(main_version):
        raise ValueError("A newer version is already on main")
    if tag_commit and tag_commit != head:
        raise ValueError("The release tag already belongs to another commit")
    for tag in tags:
        if tag.startswith("v"):
            try:
                newer = version_tuple(tag[1:]) > version_tuple(version)
            except ValueError:
                continue
            if newer:
                raise ValueError(f"Refusing to overwrite latest after {tag}")


def promote(ref, version):
    if ref not in ("refs/heads/main", f"refs/heads/release/v{version}"):
        raise ValueError("Not an authorized release ref")
    if version != checked_version(Path.cwd()):
        raise ValueError("Version differs from checked-out candidate")
    head = git("rev-parse", "HEAD")
    # Fetch current main and tags, not the snapshot at the start of the workflow.
    git("fetch", "--tags", "origin", "+refs/heads/main:refs/remotes/origin/main")
    remote_ref = git("ls-remote", "--refs", "origin", ref).split()
    if remote_ref != [head, ref]:
        raise ValueError("The selected release ref has changed; test the current commit")
    if subprocess.run(["git", "merge-base", "--is-ancestor", "origin/main", head]).returncode:
        raise ValueError("Candidate is behind main; integrate main and test again")
    tag = f"v{version}"
    tags = git("tag", "--list").splitlines()
    tag_commit = git("rev-parse", f"refs/tags/{tag}^{{commit}}") if tag in tags else None
    validate_promotion(
        version, read_version(git("show", "origin/main:app/version.py")), head, tag_commit, tags
    )
    refs = [f"{head}:refs/heads/main"]
    if not tag_commit:
        refs.append(f"{head}:refs/tags/{tag}")
    # Atomic prevents a tag without the corresponding main promotion. Git's
    # normal fast-forward guard protects concurrent writes to main.
    subprocess.run(["git", "push", "--atomic", "origin", *refs], check=True)
    return head


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    print(promote(args.ref, args.version))


if __name__ == "__main__":
    main()

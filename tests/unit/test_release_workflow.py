"""Release decisions and fast-forward promotion are tested without remote credentials."""

import subprocess

import pytest

from tools.ci_plan import browser_selection, release_intent
from tools.promote_release import promote, validate_promotion
from tools.release_version import bump, checked_version


def test_scope_includes_smoke_and_all_changed_features():
    assert browser_selection(["app/static/js/games/memory.js", "tests/e2e/test_timers.py"]) == (
        "smoke or test_dashboard or test_games or test_timers"
    )
    assert browser_selection(["docs/TESTING.md"]) == "smoke"
    assert browser_selection(["app/static/style.css"]) == ""
    assert browser_selection(["tests/e2e/browser_helpers.py"]) == ""
    assert browser_selection(["app/routes.py", "app/static/js/games/memory.js"]) == ""


@pytest.mark.parametrize(
    "event,ref,previous,requested,expected",
    [
        ("push", "refs/heads/main", "0.10.0", "", True),
        ("push", "refs/heads/main", "0.10.1", "", False),
        ("push", "refs/heads/codex/games", None, "", False),
        ("push", "refs/heads/release/v0.10.1", None, "", True),
        ("pull_request", "refs/pull/42/merge", None, "", False),
        ("workflow_dispatch", "refs/heads/main", None, "", False),
        ("workflow_dispatch", "refs/heads/main", None, "0.10.1", True),
        ("workflow_dispatch", "refs/heads/release/v0.10.1", None, "", False),
        ("workflow_dispatch", "refs/heads/release/v0.10.1", None, "0.10.1", True),
    ],
)
def test_release_intent(event, ref, previous, requested, expected):
    assert release_intent(event, ref, "0.10.1", previous, requested) == expected


@pytest.mark.parametrize(
    "event,ref,previous,requested",
    [
        ("push", "refs/heads/main", "0.11.0", ""),
        ("push", "refs/heads/main", None, ""),
        ("push", "refs/heads/release/v0.10.2", None, ""),
        ("push", "refs/heads/release/typo", None, ""),
        ("workflow_dispatch", "refs/heads/codex/games", None, "0.10.1"),
        ("workflow_dispatch", "refs/heads/main", None, "0.10.2"),
    ],
)
def test_incorrect_release_is_rejected(event, ref, previous, requested):
    with pytest.raises(ValueError):
        release_intent(event, ref, "0.10.1", previous, requested)


def fake_version(root, version="0.10.1"):
    (root / "app").mkdir(exist_ok=True)
    (root / "app/version.py").write_text(f'VERSION = "{version}"\n')
    (root / "Dockerfile").write_text(f'LABEL org.opencontainers.image.version="{version}"\n')


def test_bump_derives_docker_label_and_reuses_version(tmp_path):
    fake_version(tmp_path)
    assert bump(tmp_path, "minor") == "0.11.0"
    assert bump(tmp_path, "0.11.0") == "0.11.0"
    assert checked_version(tmp_path) == "0.11.0"
    with pytest.raises(ValueError):
        bump(tmp_path, "0.10.2")
    with pytest.raises(ValueError):
        bump(tmp_path, "banana")
    assert checked_version(tmp_path) == "0.11.0"
    (tmp_path / "Dockerfile").write_text('LABEL org.opencontainers.image.version="0.0.0"')
    with pytest.raises(ValueError, match="Docker label"):
        checked_version(tmp_path)


def test_old_or_conflicting_release_cannot_move_latest():
    validate_promotion("0.10.1", "0.10.1", "head", "head", ["v0.9.9", "v0.10.1"])
    with pytest.raises(ValueError, match="newer version"):
        validate_promotion("0.10.1", "0.10.2", "head", None, [])
    with pytest.raises(ValueError, match="another commit"):
        validate_promotion("0.10.1", "0.10.1", "head", "other", ["v0.10.1"])
    with pytest.raises(ValueError, match="latest"):
        validate_promotion("0.10.1", "0.10.1", "head", None, ["v0.11.0"])


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def test_candidate_fast_forward_and_tag_in_temporary_git_repo(tmp_path, monkeypatch):
    repo = tmp_path / "checkout"
    remote = tmp_path / "remote.git"
    repo.mkdir()
    remote.mkdir()
    git(remote, "init", "--bare", "-b", "main")
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "CI Test")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "remote", "add", "origin", str(remote))
    fake_version(repo)
    git(repo, "add", ".")
    git(repo, "commit", "-m", "baseline")
    git(repo, "push", "origin", "main")
    main = git(repo, "rev-parse", "HEAD")
    branch = "release/v0.10.2"
    git(repo, "checkout", "-b", branch)
    bump(repo, "patch")
    git(repo, "commit", "-am", "candidate")
    git(repo, "push", "origin", branch)
    assert git(remote, "rev-parse", "main") == main
    assert git(remote, "tag", "--list") == ""
    # Repair the untagged candidate under the same version.
    (repo / "repair").write_text("fix")
    git(repo, "add", "repair")
    git(repo, "commit", "-m", "repair")
    with pytest.raises(ValueError, match="ref has changed"):
        monkeypatch.chdir(repo)
        promote(f"refs/heads/{branch}", "0.10.2")
    git(repo, "push", "origin", branch)
    monkeypatch.chdir(repo)
    head = promote(f"refs/heads/{branch}", "0.10.2")
    assert git(remote, "rev-parse", "main") == head
    assert git(remote, "rev-parse", "v0.10.2") == head
    assert promote(f"refs/heads/{branch}", "0.10.2") == head
    # Once published/tagged, repairing the same version is no longer allowed.
    (repo / "repair").write_text("another fix")
    git(repo, "commit", "-am", "new source")
    git(repo, "push", "origin", branch)
    with pytest.raises(ValueError, match="another commit"):
        promote(f"refs/heads/{branch}", "0.10.2")
    assert git(remote, "rev-parse", "main") == head


def test_plan_keeps_earlier_feature_changes_on_followup_commit(tmp_path, monkeypatch):
    from tools.ci_plan import main as plan

    repo = tmp_path / "checkout"
    remote = tmp_path / "remote.git"
    repo.mkdir()
    remote.mkdir()
    git(remote, "init", "--bare", "-b", "main")
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "CI Test")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "commit.gpgsign", "false")
    git(repo, "remote", "add", "origin", str(remote))
    fake_version(repo)
    git(repo, "add", ".")
    git(repo, "commit", "-m", "baseline")
    git(repo, "push", "origin", "main")
    git(repo, "checkout", "-b", "codex/memory")
    feature = repo / "app/static/js/games/memory.js"
    feature.parent.mkdir(parents=True)
    feature.write_text("// first change")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "feature")
    before = git(repo, "rev-parse", "HEAD")
    (repo / "README.md").write_text("followup")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "documentation")
    monkeypatch.chdir(repo)
    output = tmp_path / "outputs"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setattr(
        "sys.argv",
        ["ci_plan", "--event", "push", "--ref", "refs/heads/codex/memory", "--before", before],
    )
    plan()
    assert output.read_text().splitlines() == [
        "version=0.10.1",
        "publish=false",
        "full=false",
        "selection=smoke or test_dashboard or test_games",
    ]

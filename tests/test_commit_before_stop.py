"""Behaviour tests for the Stop hook: work on a ticket branch is committed and pushed before Claude stops."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "plugins/eng/hooks/commit_before_stop.py"


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repo(tmp_path):
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    work = tmp_path / "work"
    work.mkdir()
    git(work, "init", "-q", "-b", "main")
    git(work, "config", "user.email", "dev@example.test")
    git(work, "config", "user.name", "Dev")
    (work / "README.md").write_text("hello\n")
    git(work, "add", "-A")
    git(work, "commit", "-qm", "init")
    git(work, "remote", "add", "origin", str(remote))
    git(work, "push", "-q", "-u", "origin", "main")
    git(work, "remote", "set-head", "origin", "main")
    git(work, "switch", "-qc", "task-44-refunds")
    git(work, "push", "-q", "-u", "origin", "task-44-refunds")
    return work


def stop(repo, active=False, env=None):
    payload = {"hook_event_name": "Stop", "cwd": str(repo), "stop_hook_active": active}
    return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True,
                          cwd=repo, env=env)


def test_clean_and_pushed_branch_may_stop(repo):
    assert stop(repo).returncode == 0


def test_uncommitted_changes_block_the_stop(repo):
    (repo / "refund.py").write_text("x = 1\n")
    result = stop(repo)
    assert result.returncode == 2
    assert "refund.py" in result.stderr
    assert "commit" in result.stderr and "push" in result.stderr
    assert "wip" in result.stderr


def test_once_on_github_unpushed_commits_block_the_stop(repo):
    (repo / "refund.py").write_text("x = 1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "[TASK-44] feat: refund")
    result = stop(repo)
    assert result.returncode == 2
    assert "1 unpushed commit" in result.stderr


def test_local_commits_may_wait_until_the_branch_is_pushed_for_review(repo):
    # v4.10: push happens before the review (opening the PR) and after the fixes — not on every stop.
    git(repo, "switch", "-qc", "task-45-new")
    (repo / "a.py").write_text("a = 1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "[TASK-45] feat: a")
    assert stop(repo).returncode == 0


def test_uncommitted_work_on_a_never_pushed_branch_is_still_committed(repo):
    git(repo, "switch", "-qc", "task-45-new")
    (repo / "a.py").write_text("a = 1\n")
    result = stop(repo)
    assert result.returncode == 2
    assert "commit" in result.stderr
    assert "git push" not in result.stderr  # nothing to push yet: the branch goes up when the PR opens


def test_default_branch_is_never_blocked(repo):
    git(repo, "switch", "-q", "main")
    (repo / "scratch.txt").write_text("notes\n")
    assert stop(repo).returncode == 0


def test_second_attempt_is_allowed_to_avoid_a_loop(repo):
    (repo / "refund.py").write_text("x = 1\n")
    assert stop(repo, active=True).returncode == 0


def test_opt_out_with_environment_variable(repo):
    import os
    (repo / "refund.py").write_text("x = 1\n")
    assert stop(repo, env={**os.environ, "ENG_COMMIT_BEFORE_STOP": "0"}).returncode == 0


def test_merge_or_rebase_in_progress_is_left_alone(repo):
    (repo / ".git" / "MERGE_HEAD").write_text("0" * 40 + "\n")
    (repo / "refund.py").write_text("x = 1\n")
    assert stop(repo).returncode == 0


def test_outside_a_git_repository_does_nothing(tmp_path):
    assert stop(tmp_path).returncode == 0


def test_hook_is_registered_for_stop():
    hooks = json.loads((HOOK.parent / "hooks.json").read_text())["hooks"]
    commands = [hook["command"] for entry in hooks["Stop"] for hook in entry["hooks"]]
    assert any("commit_before_stop.py" in command for command in commands)

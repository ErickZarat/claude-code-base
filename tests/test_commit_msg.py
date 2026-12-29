"""Behaviour tests for the commit-msg hook shipped to projects: every commit message starts with a source tag."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/eng/template/.github/scripts/eng_commit_msg.py"
CONFIG = Path(__file__).resolve().parents[1] / "plugins/eng/template/.pre-commit-config.yaml"


def check(tmp_path, message):
    path = tmp_path / "COMMIT_EDITMSG"
    path.write_text(message)
    return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)


@pytest.mark.parametrize("message", [
    "[TASK-44] feat(refunds): add endpoint (1.2)", "[BUG-10] fix: null total", "[PLAN:add-refunds] docs(spec): propose",
    "[ADR-7] docs(decision): use Exposed", "[MAINT] chore(eng): update standards", "[NO-ISSUE] fix: hotfix",
    "Merge branch 'main' into task-44", "Revert \"[TASK-44] feat: x\"", "fixup! [TASK-44] feat: x",
    "squash! [TASK-44] feat: x", "amend! [TASK-44] feat: x",
    "# Please enter the commit message\n[TASK-44] feat: after a comment line",
])
def test_tagged_and_git_generated_messages_pass(tmp_path, message):
    assert check(tmp_path, message).returncode == 0


@pytest.mark.parametrize("message", ["feat: no tag", "[task-44] feat: x", "[CHANGE:x] docs: x", "[PLAN:] docs: x", "[MAINT]chore: x"])
def test_untagged_messages_fail_with_the_accepted_tags(tmp_path, message):
    result = check(tmp_path, message)
    assert result.returncode == 1
    for tag in ("[TASK-44]", "[PLAN:<change>]", "[ADR-<n>]", "[MAINT]", "[NO-ISSUE]"):
        assert tag in result.stderr


def test_hook_runs_at_the_commit_msg_stage():
    config = CONFIG.read_text()
    assert "eng_commit_msg.py" in config and "commit-msg" in config

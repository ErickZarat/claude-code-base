"""Guards `/eng:task … worktree`: the ticket gets its own git worktree before any ticket work starts."""

from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/eng"
TASK = (PLUGIN / "skills/task/SKILL.md").read_text()
ROUTER = (PLUGIN / "skills/router/SKILL.md").read_text()


def worktree_step() -> str:
    return TASK.split("## 0. Worktree", 1)[1].split("\n## ", 1)[0]


def test_task_accepts_the_worktree_argument():
    hint = next(line for line in TASK.splitlines() if line.startswith("argument-hint:"))
    assert "worktree" in hint


def test_worktree_comes_before_any_ticket_work():
    assert TASK.index("## 0. Worktree") < TASK.index("## 1. Start clean") < TASK.index("## 3. Claim")
    step = worktree_step()
    assert "only the ticket number" in step.lower()


def test_worktree_uses_claude_codes_tool_with_a_git_fallback():
    step = worktree_step()
    assert "EnterWorktree" in step
    assert ".claude/worktrees/" in step
    assert "git worktree add" in step
    assert "SYNC branch" in step  # the worktree's branch is the ticket branch


def test_existing_worktree_is_resumed_not_recreated():
    step = worktree_step().lower()
    assert "git worktree list" in step and "resume" in step


def test_branch_step_is_skipped_inside_the_worktree():
    claim = TASK.split("## 3. Claim", 1)[1].split("\n## ", 1)[0]
    assert "worktree" in claim.lower()


def test_worktree_is_cleaned_up_after_merge():
    assert "ExitWorktree" in TASK and "git worktree remove" in TASK


def test_router_routes_worktree_requests():
    assert "/eng:task next worktree" in ROUTER

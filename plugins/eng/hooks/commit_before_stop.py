#!/usr/bin/env python3
"""
Stop hook: before Claude ends a turn (a question, a checkpoint, an error, done), work on a ticket branch must be
committed — and, once the branch is on GitHub (it goes up when the PR opens for review), pushed too, so no commit is
left behind after the review fixes. Exit 2 sends the instructions back to Claude, which does it and stops again.

Never blocks: on the default branch, outside a git repo, mid-merge/rebase, on the second attempt
(`stop_hook_active`), or with ENG_COMMIT_BEFORE_STOP=0.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

BLOCK = 2
MAX_FILES_LISTED = 10
IN_PROGRESS_MARKERS = ("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD")


def git(cwd: Path, *args: str) -> str | None:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def default_branch(cwd: Path) -> str:
    head = git(cwd, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.split("/", 1)[1]
    return "main" if git(cwd, "rev-parse", "--verify", "--quiet", "main") else "master"


def on_github(cwd: Path) -> bool:
    """The branch has an upstream — it was pushed when its PR opened for review."""
    return bool(git(cwd, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"))


def unpushed_commits(cwd: Path) -> int:
    """Commits not yet on the upstream. A branch never pushed has none to count: its commits go up before review."""
    return int(git(cwd, "rev-list", "--count", "@{u}..HEAD") or 0) if on_github(cwd) else 0


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        payload = {}
    if payload.get("stop_hook_active") or os.environ.get("ENG_COMMIT_BEFORE_STOP") == "0":
        return 0
    cwd = Path(payload.get("cwd") or os.getcwd())
    git_dir = git(cwd, "rev-parse", "--absolute-git-dir")
    if not git_dir:
        return 0
    if any((Path(git_dir) / marker).exists() for marker in IN_PROGRESS_MARKERS):
        return 0
    branch = git(cwd, "rev-parse", "--abbrev-ref", "HEAD")
    if not branch or branch == "HEAD" or branch == default_branch(cwd):
        return 0

    changed = [line[3:] for line in (git(cwd, "status", "--porcelain") or "").splitlines() if line.strip()]
    pushed_before = on_github(cwd)
    ahead = unpushed_commits(cwd)
    if not changed and not ahead:
        return 0

    lines = ["eng: commit and push your work before stopping." if pushed_before else "eng: commit your work before stopping."]
    if changed:
        shown = ", ".join(changed[:MAX_FILES_LISTED]) + (" …" if len(changed) > MAX_FILES_LISTED else "")
        lines.append(f"- {len(changed)} uncommitted file(s): {shown}. Commit them with the ticket tag — "
                     "`<tag> wip: <what is in progress>` if unfinished. Never commit .env files, secrets or build "
                     "output: leave those out (or add them to .gitignore).")
    if pushed_before:
        if ahead:
            lines.append(f"- {ahead} unpushed commit(s).")
        lines.append("- The branch is on GitHub, so push: `git push`. Never force-push.")
    lines.append("- Then finish what you were saying.")
    print("\n".join(lines), file=sys.stderr)
    return BLOCK


if __name__ == "__main__":
    sys.exit(main())

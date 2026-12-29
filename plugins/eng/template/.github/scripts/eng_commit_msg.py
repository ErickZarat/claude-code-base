#!/usr/bin/env python3
"""
commit-msg hook (pre-commit): every commit message starts with a source tag, so `git log --grep` finds all work
for a ticket, an OpenSpec change/plan or a decision.

Accepted: [<KIND>-<n>] (GitHub issue: TASK, BUG, FEATURE, …) · [PLAN:<change>] (OpenSpec change or plan) ·
[ADR-<n>] (decision record) · [MAINT] (repo / eng upkeep) · [NO-ISSUE] (last resort).
Git-generated messages (Merge, Revert, fixup!/squash!/amend!) pass.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

TAG = re.compile(r"^\[([A-Z][A-Z0-9]*-[0-9]+|PLAN:[a-z0-9][a-z0-9-]*|MAINT|NO-ISSUE)\] \S")
GIT_GENERATED = ("Merge ", "Revert ", "fixup! ", "squash! ", "amend! ")
HELP = """Commit message must start with a source tag:
  [TASK-44] feat(refunds): …       work for a GitHub issue ([BUG-10], [FEATURE-3], [ISSUE-7], …)
  [PLAN:<change>] docs(spec): …    OpenSpec change or plan (proposal, specs, epic sync, archive)
  [ADR-<n>] docs(decision): …      decision record made outside a ticket
  [MAINT] chore(eng): …            repo or eng upkeep (setup, retro, CI, dependencies, docs)
  [NO-ISSUE] fix: …                last resort — prefer creating a ticket (/eng:task new)"""


def first_line(message: str) -> str:
    return next((line for line in message.splitlines() if line.strip() and not line.startswith("#")), "")


def main() -> int:
    subject = first_line(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace"))
    if subject.startswith(GIT_GENERATED) or TAG.match(subject):
        return 0
    print(f"{HELP}\nGot: {subject!r}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

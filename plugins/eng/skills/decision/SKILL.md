---
name: decision
description: Use when a design chooses between real alternatives or changes architecture — record it in docs/decisions/ with decisions.py.
model: sonnet
---

# Record a decision

When: a choice between real alternatives (storage engine, sync vs async, pagination strategy, library, API shape),
an architecture change, or reversing an earlier decision. Not for obvious or easily reversible details.

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decisions.py" new --title "<decision as a short statement>" [--change <openspec change>] [--supersedes <n>]`
   (fallback path: `find ~/.claude/plugins -path '*claude-code-base/eng/*/scripts/decisions.py' | head -1`).
2. Fill the four sections briefly: **Context** (forces, constraints), **Options considered** (2–4, one line each with
   the main trade-off), **Decision** (one or two sentences), **Consequences** (what gets easier/harder; what would
   make us revisit). Facts only — no invented numbers.
3. Status stays `Proposed` until the user agrees; then set `Accepted`.
4. Link it from the PR body (*Decisions* line). During ticket work never edit the change's `design.md` — parallel PRs
   would conflict; `/eng:spec --before-archive` links every record of the change into `design.md` in one commit.
   Outside a ticket (no open PR for the change), link it from `design.md` directly and commit it as
   `[ADR-<n>] docs(decision): <title>` (inside a ticket the ticket's tag is used). `decisions.py list` shows all records.

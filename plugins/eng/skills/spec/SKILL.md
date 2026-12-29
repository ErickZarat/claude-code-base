---
name: spec
description: Check an OpenSpec change is ready — spec lint, scenario IDs for tests, ambiguity questions; with --before-archive, every scenario tested.
disable-model-invocation: true
argument-hint: "[change-name] [--before-archive]"
model: sonnet
---

# Spec check

`S` = `"${CLAUDE_PLUGIN_ROOT}/scripts"` (fallback: `find ~/.claude/plugins -path '*claude-code-base/eng/*/scripts' -type d | head -1`);
`SYNC` = `python3 $S/github_sync.py`.
Change = the argument, or the only folder in `openspec/changes/` other than `archive/` (several → ask).

## Before implementing (default) — run after `/opsx:propose`, before `/eng:epic`
1. `python3 $S/spec_lint.py --change openspec/changes/<change>` — deterministic: missing scenarios / WHEN / THEN,
   vague wording, no error cases, requirements without a task, missing *Non-functional requirements*, task
   dependency cycles, L-sized tasks.
2. **Dependency review** (this is where dependencies should be decided, not during coding): for each task, which
   earlier tasks must be *merged* first because it uses what they create (tables, endpoints, types, config, events)?
   Propose missing `(after: …)` annotations and flag annotations that are not real dependencies — over-constrained
   plans stop two devs working in parallel. Show the lint's **Plan** (levels, critical path, max parallel).
3. Read `proposal.md`, the delta specs and `tasks.md` **once** and add what a script can't see — max 10 items:
   ambiguous behaviour, contradictions between artifacts, missing edge cases, unstated limits, contract changes without
   a *Contracts* section, a design choice that deserves a decision record. Phrase each as a question with a suggested answer.
4. Show: lint ERRORs, WARNs, the plan, your dependency proposals and questions — then ask the user: **fix all** · **choose** · **leave as is**. Never edit
   artifacts before they answer. Fix with OpenSpec's own flow (edit the artifacts), then re-run step 1.
5. When lint has no ERROR: `python3 $S/trace.py --change openspec/changes/<change> --list` and show the scenario IDs —
   tests will carry `spec: <id>` markers. Next: `/eng:epic`.

## `--before-archive` — run before `/opsx:archive`
1. `SYNC sync --change openspec/changes/<change>` ticks tasks whose ticket is closed; then every task in `tasks.md` is
   `[x]` and no ticket is open (`gh issue list --label "change:<change>" --state open`). Commit the ticked `tasks.md`
   as `[PLAN:<change>] chore(openspec): close tasks before archive`.
2. `python3 $S/trace.py --change openspec/changes/<change> --fail-untested` — every scenario has a test. Report
   stale markers too.
3. `python3 $S/spec_lint.py --change openspec/changes/<change>` — no ERROR.
4. Follow-ups: `SYNC followups --change openspec/changes/<change> --fail-open`. Each open one needs an outcome
   before archiving — **fixed** (a merged PR closes it), **moved** to another change
   (`SYNC followup --change openspec/changes/<other> --register <n>`, then remove this change's label), or
   **accepted** as won't-fix (close it with a comment giving the reason). List them with the user; don't archive
   while any is open.
5. Decision records of this change (`python3 $S/decisions.py list`, those made with `--change <change>`) are linked
   from `design.md` (a *Decisions* list) — add missing links and commit with the ticked `tasks.md`.
6. All green → suggest `/opsx:verify` (if enabled) then `/opsx:archive`. Anything missing → list it; do not archive.

# Changelog

All notable changes to the `eng-standards` plugin. Versions follow semver; the version lives in
`plugins/eng-standards/.claude-plugin/plugin.json`.

## [5.0.0] — 2026-12-29
### Changed — source tags say where the work comes from
- New tags besides `[<KIND>-<n>]`: `[PLAN:<change>]` (OpenSpec change or `plan-change` plan, outside a ticket —
  proposal, specs, epic sync, archive), `[ADR-<n>]` (decision record outside a ticket), `[MAINT]` (repo / eng upkeep:
  setup, retro, CI, dependencies, docs). `[NO-ISSUE]` stays as a last resort.
- PR title check accepts the five tags; the PR checklist asks `Closes #n` and acceptance criteria only of ticket PRs
  (an `[ADR-7]` title is not matched against `Closes #7`).
- New commit-msg hook `.github/scripts/eng_commit_msg.py` (pre-commit, `stages: [commit-msg]`, managed by the
  installer) rejects commits without a tag; Merge/Revert/fixup!/squash!/amend! pass.
- `github_sync.py tag --plan <change>` prints `[PLAN:<change>]`.
- epic, spec (`--before-archive`), decision, plan-change, setup and retro commit with their tag; workflow rule, PR
  template and README list the tags.
### Breaking
- Projects' CI now rejects `[CHANGE:…]`-style or other unknown tags, and local commits without a tag once the
  commit-msg hook is installed.
### Migration
- Re-run `/eng:setup` (workflow rule, PR template, pre-commit config, new script), then once per clone:
  `pre-commit install --hook-type pre-commit --hook-type commit-msg`. Old `[NO-ISSUE]` history needs no change.

## [4.13.0] — 2026-12-29
### Changed — no more `/opsx:apply` in eng projects
- Template CLAUDE.md: never run or suggest `/opsx:apply` (OpenSpec suggests it after a proposal); the next steps are
  `/eng:spec` → `/eng:epic` → `/eng:task next`.
- Router: "apply the change" / "implement the proposal" → `/eng:spec`, `/eng:epic` (confirmed), `/eng:task next`.
### Migration
- Re-run `/eng:setup` for the CLAUDE.md line (CLAUDE.md is project-owned: accept the suggested addition).

## [4.12.1] — 2026-12-29
### Fixed
- `/eng:task` step 5 still mentioned the removed PR size check; the guard test now also catches "over budget" / "PR size".

## [4.12.0] — 2026-12-14
### Changed — the same findings table every time, and a checkpoint you answer with a click
- Review report: one fixed findings table `| # | Sev | ID | Area | Location | Finding | Proposed fix |` with severity
  icons 🔴 🟠 🟡 💡 ❓, sorted by severity, under a `Findings — 🔴 n · 🟠 n …` heading; same headings and order every
  round and every PR.
- Checkpoint always uses AskUserQuestion with clickable options, never typed IDs: 1. **Fix all** · 2. **Fix the
  recommended set** (IDs and why anything is skipped in the description) · 3. **Fix 🔴 and 🟠 only** · 4. **Stop here**.
  Follow-up candidates come as a second, multi-select question (unticked = fix here).

## [4.11.0] — 2026-12-14
### Removed — the 600-line PR budget
- `scripts/pr_size.py` and its `/eng:dod` gate, the `spec_lint` warning for sections over ~600 lines, the `[eng]`
  OpenSpec rule capping sections, the task plan's "split over ~600", the review's "past the size budget" follow-up
  reason, and the PR template's "within the size budget" line.
- Kept: one PR per `## N.` section, task sizes (S≈100, M≈250, L≈500) and `spec_lint`'s per-section estimate — it still
  decides whether a ticket plan runs on opus (~250+) or sonnet.
### Migration
- Re-run `/eng:setup` (PR template, `[eng]` rules in `openspec/config.yaml`). Projects can drop `ENG_PR_MAX_LINES`.

## [4.10.0] — 2026-12-14
### Changed — push before the review and after the fixes, not on every commit
- Commits stay local while implementing; the ticket branch is pushed before the review (PR opens) and after the
  review fixes. Every stop still commits everything (`<tag> wip: …` if unfinished).
- Stop hook: blocks on uncommitted work on any ticket branch, and on unpushed commits only once the branch is on
  GitHub (has an upstream) — so nothing is left unpushed after the fixes, and nothing is pushed mid-implementation.
- `/eng:task` step 4, the review remediation step and the workflow rule say the same.
### Migration
- Re-run `/eng:setup` for the workflow rule.

## [4.9.0] — 2026-12-14
### Added — commit and push before stopping
- Workflow rule: on a ticket branch push each commit right away; before ending any turn (question, checkpoint, error,
  done) commit everything — `<tag> wip: …` if unfinished — and push. Never on the default branch.
- New Stop hook `hooks/commit_before_stop.py`: with uncommitted or unpushed work on a non-default branch it sends
  Claude back to commit and push (`git push -u origin <branch>` the first time) before stopping. Skipped outside git,
  on the default branch, during merge/rebase/cherry-pick, on the second attempt, or with `ENG_COMMIT_BEFORE_STOP=0`.
- `/eng:task` step 4 says the same; workflow rule trimmed to stay compact.
### Migration
- Re-run `/eng:setup` for the workflow rule. The hook ships with the plugin (`/plugin marketplace update`).

## [4.8.0] — 2026-12-14
### Changed — fix in the same PR first; follow-ups only when confirmed
- Review checkpoint: the recommended choice is **Fix in this PR** (BLK, MAJ, MIN; S when trivial). "Ticket the
  minors" is gone.
- Follow-ups are only *proposed*, one line each with its reason, when the fix belongs to another ticket, needs a new
  module/config/workflow/dependency outside the ticket, waits on a product decision, or would push the PR past the
  size budget — and created only after the user's explicit confirmation.
- `--auto` fixes in the PR and never creates follow-ups (candidates are listed in the report).
- Minor-fix rule: a fix that grows beyond what the finding needs stops and asks instead of deferring on its own.

## [4.7.0] — 2026-12-14
### Added — `/eng:task … worktree`
- `/eng:task next worktree` / `/eng:task 33 worktree`: before any ticket work, resolves only the ticket number, then
  creates and enters a git worktree at `.claude/worktrees/<branch>` on the ticket branch — Claude Code's
  `EnterWorktree` when available, else `git worktree add`. An existing worktree for the ticket is resumed, never
  duplicated; `.claude/worktrees/` is git-ignored; the graph is rebuilt there with `graphify update .`; after merge
  the report suggests `ExitWorktree` + `git worktree remove`.
- Router: "work on a ticket in its own worktree" → `/eng:task … worktree`.

## [4.6.0] — 2026-12-09
### Changed — opus plans only where they pay off
- `/eng:task` step 3b: the `planner` runs on opus only for section tickets estimated at ~250+ changed lines (M+).
  Bugs (lite path), follow-ups and small sections are planned in the session on sonnet. Every plan is written to
  `.reviews/<branch>/plan.md`.
- After an opus plan, `/eng:task` suggests `/clear` before implementing; `/eng:task <#>` resumes from the plan file.
- Router and README reflect the threshold.

## [4.5.0] — 2026-12-09
### Fixed — follow-up issues were invisible to `/eng:task next`, `/eng:status` and archiving
- New `github_sync.py followup`: opens the deferred-findings issue with labels `follow-up` + `change:<change>`, the
  change's milestone, and records it under `followups` in `github.json` (outside `tasks.md` and the section
  numbering; re-sync keeps it). `--register <n>` adopts an issue created by hand.
- `next` falls back to open follow-ups when no section is ready; `status` lists them as `F` rows. Both also find
  follow-ups that are only labelled on GitHub.
- New `github_sync.py followups [--fail-open]`; `/eng:spec --before-archive` blocks archiving while any is open —
  each must be fixed, moved to another change, or accepted as won't-fix with a reason.
- The review checkpoint's "ticket the minors" uses `followup` instead of a bare `gh issue create` (lite path still
  creates a plain issue labelled `follow-up`).
### Migration
- Existing follow-ups: `github_sync.py followup --change openspec/changes/<change> --register <n>` for each.

## [4.4.0] — 2026-12-08
### Changed — OpenSpec artifacts are read-only during a ticket
- `/eng:task` *When the spec has a gap*: the change's proposal, design, specs and tasks are never edited by hand in a
  ticket. Technical choice → `/eng:decision` record linked from the PR; product/scope question → stop, ask, *Pending
  decisions*; spec wrong or incomplete → `planner` on opus in the new `mode: amend` (edits through `openspec
  instructions`, runs `spec_lint`, shows the diff) and, once approved, its own `docs(spec):` commit in the same PR.
  New tasks are listed for `/eng:epic`, never written into `tasks.md`.
- `decision` links records from the PR body during ticket work; `/eng:spec --before-archive` links the change's
  records into `design.md` in one commit.
- Router: "the spec is wrong / missing a scenario" → planner amend. PR template: new *Decisions* section.
### Fixed
- `planner` proposal mode called `spec_lint.py` without `--change`.
### Migration
- Re-run `/eng:setup` for the PR template's *Decisions* section.

## [4.3.0] — 2026-12-07
### Changed — fewer tokens per request
- Skills pin a cheaper model: `decision`, `spec`, `epic`, `retro` → sonnet; `status` → haiku. The router no longer
  sends decisions to opus.
- `tdd`, `interface-first-design`, `plan-change`, `secure-self-review` are now manual-only (`/eng:<name>`): the rules
  already enforce them, and `/eng:task`, `/eng:dod`, `/eng:review` read their SKILL.md by path when a step needs them.
  Their descriptions no longer ride on every request. The router reaches all of them.
- `/eng:task` suggests `/clear` before the review and again before the fixes; `/eng:review` resumes from the ledger
  after `/clear` (pending fixes → remediation; fixes done → gates + self-check; nothing pending → new round).
- Workflow rule condensed (~13% shorter) with every rule kept; template CLAUDE.md, testing rule and bootstrap point
  to the `/eng:` commands.
### Migration
- Re-run `/eng:setup` for the condensed workflow rule and the updated CLAUDE.md / testing rule.

## [4.2.0] — 2026-12-07
### Changed — the right model for each kind of work
- Template `.claude/settings.json` sets `"model": "sonnet"`: sessions code on sonnet. `/eng:setup` offers to add it to
  an existing `settings.json` and warns against `CLAUDE_CODE_SUBAGENT_MODEL` (it overrides every agent's model).
- New `reader` agent (haiku, read-only): finds and summarizes code, files, logs and docs, graph first, in ~30 lines.
- Workflow rule *Models and tokens*: sonnet sessions, opus only for plans and proposals (`planner`), reading more than
  ~3 files → `reader` or graphify; the main session reads only files it will edit.
- Router: "how / why / where" questions go to the `reader` on haiku.
### Migration
- Re-run `/eng:setup` (new rule section; accept the `model` line). Add `"model": "sonnet"` to `~/.claude/settings.json`.

## [4.1.0] — 2026-11-17
### Added — router and planner
- `router` skill (model-invocable): a plain message is matched to one route (eng, OpenSpec, pstack, ponytail,
  graphify), announced in one line and run. Ambiguous → one question. Reviews, epic sync and other costly routes are
  confirmed first; it never merges, pushes to the default branch or chains routes by itself.
- `planner` agent: writes an OpenSpec change (all artifacts via `openspec status` / `openspec instructions`, then
  `spec_lint`) or a ticket's plan (`.reviews/<branch>/plan.md`) from the real code (graphify).
- **Plans and proposals run on opus**: the router launches the planner on opus for new features, and `/eng:task`
  step 3b does the same for every ticket plan. Implementation stays on the session's model. Any other opus use is
  asked first; status and "how/why" questions go to haiku subagents.
- `tests/test_router.py` guards the routes (every manual eng skill reachable), the opus rules and the confirmations.

## [4.0.0] — 2026-11-15
### Changed — two reviewers instead of four (about half the review cost)
- New `correctness-reviewer` = requirements-verifier + code-reviewer: the requirement → code → test table is mandatory
  output, then tests, correctness, architecture, design, readability. `--focus requirements` for VERIFY rounds.
- New `risk-reviewer` = security-reviewer + performance-reviewer: security first, then performance;
  `--focus security|performance` for one area.
- Both keep the full checklists of the agents they replace; `tests/test_review_coverage.py` now checks every topic
  against the two, the mandatory requirements table and the `Checked:` line listing every section.
- Standard and thorough run the two (thorough on opus, plus pr-review-toolkit); quick runs `correctness-reviewer`
  alone; TARGETED/VERIFY rounds use the two with `--focus`.
### Deprecated
- `requirements-verifier`, `security-reviewer`, `performance-reviewer`, `code-reviewer` run only with
  `/eng:review-once --reviewers four`, to compare against the two on real PRs. They will be removed in a later release.
### Migration
- Nothing to change in projects. If you call the old agents by name, use the two new ones. Record which set ran in
  the ledger round header (`Reviewers: two` / `four`) so retro metrics stay comparable.

## [3.4.0] — 2026-11-14
### Added — graphify (code knowledge graph)
- `/eng:setup` offers graphify: offline, code-only graph (`GRAPHIFY_BACKEND=none graphify extract . --code-only`),
  `graphify claude install --project`, `graphify hook install`, `graphify-out/` git-ignored.
- Review packet: new **Impact (graphify)** section — code outside the diff that calls, imports or references changed
  code (read from `graphify-out/graph.json`; says how to set it up when missing).
- Task plan uses `graphify query` / `explain` for related and reusable code and lists **callers affected**
  (`graphify affected`); reviewers and the pre-reviewer query the graph before opening files; the fix brief's
  *Same class elsewhere* starts from the Impact list.
- `pr_size.py` ignores `graphify-out/`.

## [3.3.0] — 2026-11-13
### Changed — get the code right before review (from a 99-finding, 5-round PR)
- **PR size budget (~600 changed lines):** `spec_lint` estimates each section from task sizes and warns above it;
  new `scripts/pr_size.py` (lockfiles, snapshots, golden files and build output excluded; `ENG_PR_MAX_LINES`) runs in
  `/eng:dod` and stops an oversized PR with a per-folder breakdown to split by.
- **Pre-review once per PR:** new `pre-reviewer` agent (sonnet, fresh context) reads the whole PR with the self-check
  list and the plan's out-of-scope list before it opens; findings go in the ledger as round 0 and are fixed first.
- **Light self-check per task:** gates, mutation tests on the touched files (PIT / Stryker / mutmut), a quick look at
  the task diff. New CLAUDE.md row *Mutation tests*.
- **Fixes stay small:** the checkpoint's recommended choice puts minors in one follow-up issue (`DEFERRED → #n`);
  a minor fix only edits existing code (no new module, config, logging channel, workflow or dependency).
- **Plan:** *Out of scope* (copied into a new PR-body section), *Known traps* from `learned.md` and past ledgers, and a
  size estimate.
- **Review depth:** `pr-review-toolkit` agents only at `--depth thorough`; standard runs the four dedicated reviewers
  (they duplicated findings).
- **Truthful comments:** rule + checklist item — comments, README and PR text claim only what code or a test shows.
- `/eng:setup` proposes a static-analysis + mutation profile per stack (Kotlin: detekt, ktlint, Konsist, PIT ·
  TypeScript: typescript-eslint strict, knip, dependency-cruiser, Stryker · Python: ruff, import-linter, mutmut).
- `/eng:task` suggests `/eng:retro` after the change's last ticket.
### Migration
- Re-run `/eng:setup` for the new CLAUDE.md row, rule line and PR template section; fill *Mutation tests*.

## [3.2.0] — 2026-11-13
### Changed — remediation fixes the cause, not the flagged line
- Every chosen BLOCKER/MAJOR gets a **fix brief** in the ledger before any edit: failing scenario, root cause, same
  problem class elsewhere, one fix site, and two tests (reviewer's scenario + a variant) shown failing first.
  A finding seen twice also records why the previous fix missed.
- New `scripts/fix_brief_check.py <ledger>`: exits 1 for any fixed BLK/MAJ without a complete brief; part of the
  single-round exit criteria.
- code, security and performance reviewers state a concrete failing scenario (`when … → …; expected …`) for every
  BLK/MAJ, so the author has something testable.

## [3.1.0] — 2026-11-12
### Added — companion plugins
- The project template enables **ponytail** (`ponytail@ponytail`, least code that works) and **pstack**
  (`pstack@cursor-plugins`, debugging/explaining skills) for every contributor via `.claude/settings.json`.
  `/eng:setup` offers to add them to an existing `settings.json`.
- Workflow rule: where ponytail/pstack disagree with eng, eng wins (TDD for every behaviour, ports are required
  structure, doc comments on public APIs); pstack's multi-agent skills only on request.
### Removed — duplicated by ponytail
- `reuse-first` skill and the code-quality lines it duplicated (search before writing, no premature abstraction,
  why-not-how comments).
### Changed
- Template CLAUDE.md non-negotiables: least code (ponytail) and the single review round.
### Migration
- Re-run `/eng:setup` and accept the `settings.json` additions (or install both plugins at user scope). Needs `node`.

## [3.0.0] — 2026-11-11
### Changed — one PR per section, one review round per PR (≈ a fraction of the review tokens)
- **`/eng:epic` default granularity is now a `## N.` section of `tasks.md`**: one ticket = one branch = one PR; the
  section's tasks become the ticket checklist and the PR's commits (`[TASK-50] feat(x): <task> (1.2)`). Cross-section
  `after:` becomes the section ticket's "blocked by". `--group-by task` keeps the old per-task tickets.
- `spec_lint` prints a **PR plan** (one PR per section) and warns when sections form a single chain.
- Sync ticks every task of a closed section ticket in `tasks.md`.
- **`/eng:review` runs one round by default** (`--max-rounds 1`): every reviewer → checkpoint → fix the chosen findings
  → confirm with build/tests/lint + self-check (`FIXED (self-verified)`), no second AI round. 🔴/🟠 you choose not
  to fix stay OPEN and are listed under the PR's *Pending decisions*. Reviewers are unchanged (as strict as before).
- `/eng:task` works a section ticket task by task (TDD + one commit each) and runs one review round.
- OpenSpec `[eng]` tasks rules: one section = one PR-sized deliverable; tasks inside are commits.
- PR template DoD line and the workflow rule reflect the single round.
### Migration
- Changes already synced keep their granularity (`github.json` has items → per task). New changes default to
  sections; pass `--group-by task` to keep per-task PRs.
- Want the old cycle? `/eng:review --max-rounds 3`.
- Re-run `/eng:setup` to get the updated PR template, workflow rule and CLAUDE.md, and re-merge the `[eng]` rules into
  `openspec/config.yaml`.

## [2.10.0] — 2026-11-11
### Added — get it right the first time (fewer review rounds, fewer tokens)
- `checklists/self-check.md`: the reviewers' checklist for authors; `tests/test_review_coverage.py` keeps it in sync
  with every review topic (incl. SQL injection details).
- `self-check` skill: gates → packet hints (dynamic SQL, contracts) → walk the own diff against the checklist → fix.
  `/eng:dod` runs it (and no longer duplicates the security checklist).
- `/eng:task` **plan step** before the first test: files, reuse, reference pattern, ports, tests incl. edge cases,
  NFR targets, open questions.
- `/eng:bootstrap`: static analysis setup (detekt/ktlint, ESLint strict, ruff, semgrep packs) and a *Patterns*
  section in CLAUDE.md with canonical files to copy.
- `/eng:retro`: first-time-quality metrics (rounds per PR, clean first rounds, first-round findings per 100 changed
  lines); suggests lint/semgrep rules for lintable recurring findings. Ledger round headers record `changed lines`.
Reviewers are unchanged (as strict as before).

## [2.9.0] — 2026-11-11
### Added — working as a team
- **Spec-time dependencies:** `/eng:spec` reviews task dependencies (what must be merged first) and the lint prints a
  **Plan** — dependency levels, critical path, max parallel — warning when tasks form a single chain.
- **Native GitHub "blocked by" links** from `tasks.md` `after:` (with `Depends on #n` fallback); re-sync adds
  dependencies planned later.
- **`block`**: dependencies discovered while working are recorded on GitHub only (no `tasks.md` edit).
- **Claim:** `/eng:task` assigns the ticket before branching and refuses tickets assigned to others; `next` resumes
  my claims first and skips others', open-PR and blocked tickets.
- **`/eng:status`** board: done · in review · in progress · blocked (by what) · ready, with unblock hints.
### Changed
- Task PRs no longer tick `tasks.md` (parallel PRs conflicted on it); sync ticks tasks whose ticket is closed.

## [2.8.0] — 2026-11-11
### Added — spec-driven extras on top of OpenSpec (lightweight: scripts and CI, AI only at checkpoints)
1. **Spec lint** (`spec_lint.py`, `/eng:spec`): structure errors, vague wording, missing error cases, uncovered
   requirements, missing NFR section, task dependency cycles, oversized tasks; ≤10 ambiguity questions;
   `/eng:epic` stops on ERRORs.
2. **API contract check**: template CI `eng-contracts.yml` + `eng_contract_check.py` — `buf breaking` for .proto,
   `oasdiff breaking` for OpenAPI (Docker images), GraphQL/Avro flagged; override with
   `Breaking-change: approved — <reason>` in the PR body. Review packet lists *Contract changes*; architecture rule.
3. **Non-functional requirements**: OpenSpec rule for a *Non-functional requirements* section; lint warns; performance
   and security reviewers verify against it.
4. **Scenario ↔ test traceability** (`trace.py`): scenario IDs, `spec:` markers in tests, untested/stale report;
   `/eng:spec --before-archive` gate; reviewers report untested scenarios; tdd/testing rule updated.
5. **Decision records** (`decisions.py`, `decision` skill): `docs/decisions/NNNN-title.md` with supersede chains.
6. **Retro** (`findings_report.py`, `/eng:retro`): recurring review problem classes → proposed rules in
   `.claude/rules/learned.md`.
7. **Lite path** in `/eng:task` for tickets outside an OpenSpec change; `/eng:task new "title" --bug|--feature`.
8. **Task dependencies and size**: `(after: 1.1; size: S)` → "Depends on #n", `size:` labels; `next` waits for
   dependencies and lists blocked tickets.
- `openspec/config-rules.yaml`: `[eng]` rules merged into projects' `openspec/config.yaml` by bootstrap/setup.
- Coverage test: reviewers must check NFRs, contract compatibility and traceability.

Run `/eng:setup` in each project (new CI check, rules, OpenSpec rules merge).

## [2.7.0] — 2026-11-11
### Changed — ticket tags follow the issue type
- Tag format `[<KIND>-<n>]`. KIND = the issue's native type (organization repos: Bug → BUG, Feature → FEATURE,
  Task → TASK, custom types e.g. Spike → SPIKE), else a type label (bug → BUG, feature/enhancement → FEATURE,
  story → STORY, spike → SPIKE, chore → CHORE, task → TASK), else the default `ISSUE`.
- Branches follow the kind: `bug-10-null-total`, `task-44-post-refunds-endpoint`.
- `/eng:epic` tickets carry the `task` label → new `tasks.md` tags are `[TASK-n]`. Existing `[ISSUE-n]` tags are still
  recognised by sync, `next`, the PR title check and the PR checklist — no migration needed.
- `github_sync.py tag --issue <n>` prints the tag; `branch`/`title` look the kind up automatically (`--kind` to override).
- Autolinks for ISSUE-, TASK-, BUG-, FEATURE-, STORY-, CHORE-, SPIKE-.
- PR title check accepts any `[<KIND>-<n>]`; PR checklist fails when the title tag's number differs from `Closes #n`.
  Run `/eng:setup` in each project to update the CI checks, rule and PR template.

## [2.6.0] — 2026-11-11
### Fixed — secret guard false positives (reported from a project review: "key", "credentials", "secrets")
- Shell commands are parsed into program + arguments. Only arguments of programs that read file contents (`cat`,
  `less`, `cp`, `base64`, `source`, grep's file arguments, `< file`…) count as file reads; other commands are only
  checked for explicit secret file paths. `grep -rn "credentials" src/`, `kubectl get secrets`, `--set auth.key=…`,
  commit messages mentioning keys are allowed; `cat .env`, `cat ~/.aws/credentials`, `less server.key`,
  `base64 k8s/secrets/db.yaml` stay blocked.
- Source code inside a folder named `secrets/` (e.g. `com/acme/secrets/SecretService.kt`) is no longer treated as a
  secret file. Template `settings.json` drops the matching `Read(**/secrets/**)` deny rule — **existing projects:
  remove that line from `.claude/settings.json` by hand** (settings are project-owned and never overwritten).

### Added — SQL injection
- Review packet lists **Dynamic SQL candidates**: added lines that splice values into SQL (Kotlin/JS templates,
  concatenation, f-strings, `%`, `.format`, `sprintf`), with file:line.
- `security-reviewer` and `code-reviewer` (quick mode) have a concrete SQL injection checklist: bound parameters only,
  allowlisted identifiers (ORDER BY/columns/tables), LIKE escaping, IN lists, native-query escape hatches (JPA native,
  JdbcTemplate, jOOQ `DSL.field(String)`, Exposed `exec`, MyBatis `${}`, raw ClickHouse/Timescale SQL), stored
  procedures with dynamic SQL, second-order injection. Unparameterized value → BLK. Coverage test enforces it.
- Rules `security.md` and `lang/kotlin-jvm.md`: no string templates in SQL, allowlisted identifiers, LIKE escaping.

## [2.5.0] — 2026-11-11
### Changed — every review runs every dedicated reviewer again (as in 1.0)
- Default depth is `standard` for every PR, small ones included: `requirements-verifier`, `performance-reviewer`,
  the new dedicated `security-reviewer`, `code-reviewer`, and every installed pr-review-toolkit review agent.
  Triage no longer skips reviewers or picks `quick`; it only adds focus hints.
- `thorough` = the same reviewers on opus. `quick` (single combined reviewer) only when the user explicitly asks.
- `requirements-verifier` runs in every review-cycle round again (TARGETED and VERIFY included).
- New agent `security-reviewer` (sonnet): full security checklist incl. XSS, SSRF, open redirects, token handling,
  IAM/Docker/CI/Terraform in the diff.
- Template CLAUDE.md: `Minimum review depth: standard`.
- Kept from the token work (none of it removes a reviewer): shared review packet, deterministic gates first,
  sonnet default model, user checkpoint after each round.
- Coverage test now also requires standard/thorough to run all four dedicated reviewers.

## [2.4.0] — 2026-11-11
### Fixed — review coverage lost when reviewers were merged in 1.1.0
- Removed the per-reviewer finding caps (15 / 10) that could silently drop findings on large PRs.
- `code-reviewer` again covers the full secure-self-review checklist (PII in logs, generic client errors, CORS with
  credentials, outbound calls/telemetry, `.env.example`, path traversal, password hashing/crypto), plus the former
  pr-review-toolkit areas: stale comments, type design/encapsulation, needless complexity.
- Quick depth: `code-reviewer` now checks requirements/acceptance criteria itself (requirement → code → test) and
  does an efficiency pass (N+1, remote calls in loops, pagination, timeouts) when the dedicated reviewers don't run.
- TDD evidence (production code committed before its test) restored in `requirements-verifier` and `code-reviewer`.
- New `tests/test_review_coverage.py`: every review depth must cover every check the original review had — merging or
  trimming reviewers can no longer drop a check without a failing test.

## [2.3.0] — 2026-11-11
### Fixed
- The review cycle no longer starts fixing on its own. After **every** round it shows the full findings table and
  asks: fix required (BLK/MAJ/Q) · fix required + minors · choose IDs · stop. Nothing is edited until you answer;
  the decision is recorded in the ledger. `--auto` restores unattended behaviour (only when asked).
  `/eng:task` pauses at the same checkpoints; `/eng:review-once` asks before fixing.

### Added
- **Coverage** section in every review report: depth and why, reviewers run (with model), reviewers skipped and why,
  files reviewed vs changed, what was not checked, and the deeper option.
- `Minimum review depth: quick|standard|thorough` in the project's CLAUDE.md — reviews never go below it
  (enforced by `review_packet.py`). New projects get the line (default `quick`); existing projects can add it.

## [2.2.0] — 2026-11-11
### Changed
- Review finding IDs carry their type/severity: `R<round>-<code>-<n>` with codes `BLK` (blocker), `MAJ` (major),
  `MIN` (minor), `S` (suggestion), `Q` (question) — e.g. `R1-MAJ-29`, `R1-Q-29`, `R1-S-29`. One running number per
  ledger; when severity/type changes the old ID is `SUPERSEDED → <new ID>`. Existing ledgers keep their old IDs.
- Review remediation commits start with the ticket tag: `[ISSUE-44] fix(review): R1-BLK-1 …`.

## [2.1.0] — 2026-11-11
### Changed
- `/eng:epic` defaults to **milestone tracking**: one milestone per OpenSpec change plus a `change:<name>` label on
  every ticket. GitHub's Epic issue type is organization-only, so personal/free repos never showed epics.
  `--tracking epic` (parent issue + sub-issues) and `--tracking both` remain; changes synced with 2.0 keep epic mode.

### Added
- PR checklists: `/eng:task` writes *Acceptance criteria* (from the spec scenarios), *Definition of Done* and
  *Pending decisions* checklists, checks only items proven by tests/DoD results, sets milestone + labels, and keeps
  the PR draft while anything is open.
- Template `.github/pull_request_template.md` (project-owned) with the same sections.
- Template CI `eng-pr-checklist.yml` + `.github/scripts/eng_pr_checklist.py`: a ready PR must link its issue
  (`Closes #n`) and have every checklist item checked; drafts only get a report.
- Review cycle: PR checklist is an exit criterion; a checked criterion without a test is a BLOCKER.

Run `/eng:setup` in each project to install the new template files.

## [2.0.0] — 2026-11-11
### ⚠️ Breaking — plugin renamed `eng-standards` → `eng`, short commands
| Old | New |
|---|---|
| `/eng-standards:setup` | `/eng:setup` |
| `/eng-standards:bootstrap-project` | `/eng:bootstrap` |
| `/eng-standards:definition-of-done` | `/eng:dod` |
| `/eng-standards:review-cycle` | `/eng:review` |
| `/eng-standards:pr-review` | `/eng:review-once` |

**Migration (once per machine, then per project):**
```text
/plugin uninstall eng-standards@claude-code-base
/plugin marketplace update claude-code-base
/plugin install eng@claude-code-base        # user scope
/eng:setup                                  # in each project: renames the plugin id in .claude/settings.json,
                                            # installs the PR-title check and the updated workflow rule
```
Review ledgers moved to a per-branch folder: `openspec/changes/<change>/reviews/<branch>/ledger.md`.

### Added — ticket tracking, one PR per task
- `/eng:epic`: OpenSpec change → GitHub epic + one linked ticket (sub-issue) per task, or per section with
  `--group-by section`. Writes `[ISSUE-n]` into `tasks.md` and a `github.json` mapping; idempotent re-sync;
  labels `epic`/`task`; `ISSUE-` autolink; offers squash-merge-with-PR-title repo setting.
- `/eng:task <n|next>`: one ticket → branch `issue-<n>-<slug>` → TDD → `/eng:dod` → `[ISSUE-n]` commits →
  draft PR `[ISSUE-n] <type>: <task>` (`Closes #n`, `Part of #epic`) → review cycle → ready + verdict comment.
  `next` picks the first ticket that is not done, still open and has no PR. `--stack` for dependent tickets.
- `scripts/github_sync.py` (GitHub behind a port; `gh` CLI adapter) with tests on Python 3.9+.
- Template: `.github/workflows/eng-pr-title.yml` requires PR titles to start with `[ISSUE-n] ` or `[NO-ISSUE] `
  (title passed via env — no script injection; bots exempt).
- Rule (`workflow.md`): one branch + PR per ticket, `[ISSUE-n]` on commits and PR titles, DoD + review cycle on every task PR.

## [1.2.0] — 2026-11-10
### Fixed — review-cycle infinite loop (same finding reopened 3×, fixes blocked by the secret guard)
- Secret guard: heuristic checks (`password = "…"`, `user:pass@host` URLs) are skipped in test files, so tests can
  prove credentials don't leak. Real token formats (AWS, GitHub, Stripe, private keys, JWT…) are still blocked
  everywhere. Values containing fake/mock/test/sample count as placeholders.
- Secret guard messages show the flagged line (secret redacted) and tell Claude not to retry with reworded content.
- review-cycle: findings carry a fingerprint (component · problem class) matched against all ledger rows, so
  variants of a known problem reuse the ID instead of becoming new findings. `Seen` count in the ledger.
  2nd occurrence → fix the root cause across all variants; 3rd → stop and ask. A hook/tool blocking the same fix
  twice → stop and ask.
- Rule (workflow.md): never reword/obfuscate to get past a hook or guard; same error twice → stop and ask.
  Re-run `/eng-standards:setup` in projects to receive it.

## [1.1.0] — 2026-11-10
### Changed — token usage (reviews were ~79% of usage, driven by subagents)
- Reviewer agents default to cheaper models: `requirements-verifier`, `performance-reviewer` → sonnet
  (were opus); `thorough` depth escalates to opus per call.
- `pr-review` now has depth modes chosen by triage: **quick** (1 reviewer), **standard** (2–3), **thorough** (full fan-out).
  pr-review-toolkit agents only run in thorough.
- Reviewers read one shared **review packet** (`scripts/review_packet.py`: diff, changed files, requirement sources,
  triage) instead of exploring the repo independently.
- Deterministic gates (build, tests, lint, gitleaks, semgrep) run before any reviewer; reviewers don't repeat them.
- `review-cycle`: re-review rounds read only the remediation diff; VERIFY rounds use the new `fix-verifier` (haiku);
  default max rounds 5 → 3; ledger carries state instead of pasted reports.
- `pr-review`, `review-cycle` are manual-only (`disable-model-invocation`) and all skill descriptions shortened
  (< 150 chars) — they're sent on every request.
- Reviewer output is tables only, capped per reviewer.
### Added
- `code-reviewer` agent (quality + security + tests + architecture in one pass) and `fix-verifier` agent.
- Installer gitignores review packets. Validator rejects opus/inherit agent defaults and long skill descriptions.

## [1.0.0] — 2026-11-10
### Added
- Rules template: workflow (no vibe coding), code quality, architecture (ports & adapters), security, TDD testing,
  path-scoped Kotlin/JVM, TypeScript, Python, SQL/migrations rules.
- Skills: `setup`, `bootstrap-project`, `tdd`, `reuse-first`, `interface-first-design`, `plan-change`,
  `secure-self-review`, `definition-of-done`, `pr-review`, `review-cycle`.
- Agents: `requirements-verifier`, `performance-reviewer`.
- `guard_secrets.py` PreToolUse hook: blocks secret-file access, hard-coded secrets, env dumps, force push, hard reset, git clean.
- Manifest-based installer with safe updates (`.eng-new` on local modifications), ignore file, dry run, user mode.
- CI: validation, shellcheck, pytest on Ubuntu + macOS, gitleaks.

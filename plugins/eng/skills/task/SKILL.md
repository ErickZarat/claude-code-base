---
name: task
description: Work one GitHub ticket end to end — one tasks.md section (or a single bug/task) → branch, TDD per task, DoD, one PR, one review round.
disable-model-invocation: true
argument-hint: "[issue# | next | new \"title\" --bug|--feature] [worktree] [--depth standard|thorough|quick] [--stack] [--auto]"
---

# Work one ticket → one PR

A ticket is normally one `## N.` **section** of `tasks.md` (its body lists the section's tasks); older changes and
bugs have one ticket per task. Either way: **one ticket = one branch = one PR = one review round.**

`SYNC` = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/github_sync.py"` (fallback path: see the epic skill).
`<n>` = ticket number, `<tag>` = `$(SYNC tag --issue <n>)` — `[<KIND>-<n>]` where KIND comes from the issue's type, else
its type label (bug → BUG, feature/enhancement → FEATURE, task → TASK, story → STORY, chore → CHORE, spike → SPIKE),
else ISSUE. Look it up once and reuse it. `github.json` in the change folder gives the milestone / epic.
Scope is **this ticket only**. Anything else you discover goes in the PR's *Pending decisions* or the final report.

## 0. Worktree — only when `worktree` is in the arguments (e.g. `/eng:task next worktree`, `/eng:task 33 worktree`)
Do this **before any ticket work** — no claim, no reading the change, no plan yet. Resolve only the ticket number:
the number given, `SYNC next --change openspec/changes/<change>`, or for `new` create the issue first (step 2).
1. Branch name: `SYNC branch --issue <n> --title "<ticket title>"` (e.g. `task-33-refund-api`); worktree name = the
   same string.
2. **Resume:** `git worktree list` — a worktree already on that branch (e.g. after `/clear`) → enter it and skip to
   step 1 of this skill. Never create a second one.
3. Create and enter it, based on the latest default branch (`git fetch origin` first):
   - **`EnterWorktree` tool available** (Claude Code's own): call it with the worktree name. It creates
     `.claude/worktrees/<name>` and moves the session there on a throwaway branch; switch to the ticket branch with
     `git switch -c <branch> origin/<default-branch>` and delete the throwaway one with `git branch -d <it>` (never a
     hard reset).
   - **No such tool:** `git worktree add .claude/worktrees/<name> -b <branch> origin/<default-branch>`, then `cd` into
     it and run every later command there.
   Make sure `.claude/worktrees/` is git-ignored in the main checkout (add it to `.gitignore` in this ticket's PR if not).
4. The graph is git-ignored, so the worktree has none: run `graphify update .` there if graphify is set up (fast,
   code-only). Env files listed in `.worktreeinclude` are copied by Claude Code; otherwise ask the user before
   copying any `.env*`.
5. Say where you are (`Working in .claude/worktrees/<name> on <branch>`), then continue with step 1 inside it.
After the PR is merged: leave with `ExitWorktree` (or `cd` back to the main checkout) and remove it with
`git worktree remove .claude/worktrees/<name>` — suggest this in the final report.

## 1. Start clean
- `git status` must be clean (except an uncommitted `tasks.md`/`github.json` from `/eng:epic`, which this PR carries). Otherwise ask.
- If this conversation already holds another task's work, tell the user to `/clear` and re-run — one task per context keeps cost down.

## 2. Pick the ticket
- Number given → use it. `next` → `SYNC next --change openspec/changes/<change>` (the active change).
  It skips tickets whose dependencies (`after:` in tasks.md) are not merged yet and prints `blocked: #x waits for #y`.
  When no section is ready it returns an open **follow-up** of the change (deferred review findings): work it like
  the lite path inside the change — scope is the ledger rows listed in the issue, no `tasks.md` line, PR
  `Closes #<n>`. Issues created by hand can be adopted with `SYNC followup --change <dir> --register <n>`.
  `none` → nothing is ready: show what is blocked or in review; when everything is merged suggest
  `/eng:spec --before-archive`, then `/opsx:archive`.
- `new "<title>" --bug|--feature` → create the ticket first: `gh issue create --title "<title>" --label bug|feature
  --body "<what happens, expected behaviour, steps to reproduce>"` (ask for anything missing), then continue with it.
- Read only what this task needs: `gh issue view <n> --json title,body,milestone`, its line in `tasks.md`, and from the
  change folder `proposal.md`, `design.md` and the delta-spec requirements/scenarios this task implements.
- **Write down the acceptance criteria now**: one line per requirement/scenario (WHEN/THEN) this task must satisfy,
  plus the task line itself, with its scenario ID (`python3 <scripts>/trace.py --change openspec/changes/<change> --list`).
  These drive the tests and become the PR checklist.

### Lite path — the ticket belongs to no OpenSpec change (bugs, small fixes)
No `github.json` lists this issue → no proposal needed:
- Acceptance criteria come from the issue body (`## Acceptance criteria` or the expected behaviour); confirm 2–5
  criteria with the user if the issue is vague.
- **Bug:** first a failing test that reproduces it (`tdd` — follow `${CLAUDE_PLUGIN_ROOT}/skills/tdd/SKILL.md`), then the fix.
- **Specs:** search `openspec/specs/` for the behaviour. Fix restores specified behaviour → no spec change; mark the
  regression test `spec: <capability>/<scenario>`. Fix *changes* specified behaviour → stop and ask: open an OpenSpec
  change (`/opsx:propose`) or let the user approve updating the spec in this PR.
- Milestone/epic lines are omitted from the PR body; everything else in this skill applies.

## 3. Claim, then branch
- **Claim first:** `SYNC claim --issue <n>` assigns the ticket to you, so a teammate's `next` skips it. If it is
  assigned to someone else, stop and tell the user (`--force` only if they confirm the teammate handed it over).
- `git fetch origin` then `git switch -c "$(SYNC branch --issue <n> --title "<ticket title>")" origin/<default-branch>` (e.g. `bug-10-null-total`).
  In a worktree (step 0) the branch already exists — skip this.
- **Blocked:** if `next` printed `blocked: …`, or the task needs code from a ticket whose PR is not merged, offer:
  **take another ready ticket** (`SYNC status`) or **stack** (`--stack`): branch from that PR's branch, open this PR
  against it, write `Depends on #<pr>` in the body. When that PR is merged and its branch deleted, GitHub retargets
  this PR to the default branch automatically.
- **Dependency discovered while working** (the task turns out to need another ticket first):
  `SYNC block --issue <n> --by <other>` — recorded on GitHub only; never edit `tasks.md` for it. Then wait or stack.

## 3b. Plan this ticket (before the first test — 10–15 lines, shown to the user)
Most review MAJORs are design problems that are cheap to avoid here. **Resume:** if `.reviews/<branch>/plan.md`
already exists (e.g. after `/clear`), show it and go to step 4. Otherwise, who plans depends on the ticket:
- **Section ticket estimated at ~250 changed lines or more** (size M+; `spec_lint` prints the estimate): launch the
  **`planner`** agent with **model opus**, `mode: task-plan`, the ticket body and branch; it writes
  `.reviews/<branch>/plan.md`.
- **Lite path (bug or small fix), follow-up, or section under ~250 lines:** write the plan yourself here, on the
  session's model (sonnet), to `.reviews/<branch>/plan.md` — a short plan doesn't need an opus subagent.
Show the plan. When it came from the planner, suggest `/clear` before implementing: `/eng:task <#>` resumes from the
plan file, so the planning conversation isn't re-sent with every implementation turn. The plan covers:
- With a graph (`graphify-out/`): `graphify query "<behaviour>"` for related code, `graphify explain "<Symbol>"`
  for what you'll change, `graphify affected "<Symbol>"` for its callers — instead of grepping and reading files.
- **Files** to touch, and the **existing code to reuse** (`path:Symbol` — ponytail ladder: in the codebase → stdlib → installed dependency) — plus the matching
  reference pattern from CLAUDE.md *Patterns*.
- **Ports/adapters** involved (`interface-first-design` — `${CLAUDE_PLUGIN_ROOT}/skills/interface-first-design/SKILL.md`), and any contract change (backwards compatible?).
- **Behaviours = tests**, in TDD order: each acceptance criterion with its scenario ID, plus edge and failure cases
  (empty, invalid, not found, limits, permission, downstream failure/timeout).
- **NFR targets** that apply (latency, volume, security, observability) and how the code meets them
  (pagination, batching, timeouts, indexes).
- **Out of scope** — what this ticket deliberately leaves to later tasks (`tasks.md` key, e.g. "font tokens → 4.6").
  It goes into the PR body so reviewers don't raise it as missing.
- **Callers affected** (`graphify affected`): which of them must keep working, and which need the same change.
- **Known traps** for this kind of code: the problem classes in `.claude/rules/learned.md` and past ledgers
  (`findings_report.py`) that apply here, and how this code avoids each one.
- **Size**: estimated changed lines; over ~600 → propose splitting the ticket before writing code.
- **Open questions** → ask now, not in review.
Continue straight away unless there is an open question or the plan deviates from the spec.

## 4. Implement — task by task, one commit each
For a section ticket, work its tasks in order (respecting `after:` inside the section); each task = TDD cycle(s) +
one commit `<tag> <type>(<scope>): <task title> (<task key>)`, e.g. `[TASK-50] feat(refunds): add Refund entity (1.2)`.
Commits stay local until the PR opens (step 6). Before you stop for anything — a question, a checkpoint, an error —
commit what's there (`<tag> wip: <what is in progress>` if unfinished); the eng Stop hook blocks stopping with
uncommitted work on a ticket branch. Push twice: **before the review** (step 6) and **after the review fixes**.

TDD (`tdd`, `${CLAUDE_PLUGIN_ROOT}/skills/tdd/SKILL.md`) for every acceptance criterion (failing test shown first) — each test carries a marker comment with the
scenario it proves (`// spec: billing/refund-above-total-is-rejected`); ponytail's ladder before new code,
ports for anything external (`interface-first-design`, `${CLAUDE_PLUGIN_ROOT}/skills/interface-first-design/SKILL.md`); the `decision` skill when you choose between real alternatives;
contract changes (.proto/OpenAPI/events) stay backwards compatible unless the spec says otherwise.
Do **not** edit `tasks.md` in a task PR (parallel PRs would conflict on it): the merged PR closes the ticket, and
`/eng:epic` / `/eng:status` tick closed tasks in one commit.
A question only a person can answer (product rule, naming, scope) → don't guess: see *When the spec has a gap*.
After each task's commit run the light `self-check` (gates, mutation tests on touched files, a quick look at the
task's diff) and fold fixes into that task's commit or the next one.

## When the spec has a gap (any step)
The change's artifacts — `proposal.md`, `design.md`, `specs/`, `tasks.md` — are **read-only** while you work a ticket.
Never fix them by hand. When something is missing or wrong, classify it and act:
- **Technical choice that doesn't change specified behaviour** (library, pattern, data structure): record it with
  `/eng:decision` (follow `${CLAUDE_PLUGIN_ROOT}/skills/decision/SKILL.md`, `--change <change>`), link it from the PR
  body, carry on.
- **Product or scope question** (business rule, what's included, naming the user sees): **stop**, ask the user, and
  list it under *Pending decisions*. Never guess. Work that doesn't depend on the answer may continue.
- **The spec is wrong or incomplete** (missing scenario, a requirement that can't be met, a design that doesn't
  work): **stop** and offer to amend the change. On yes, launch the `planner` with **model opus**, `mode: amend`,
  the change name and the gap in the user's words. It updates the artifacts through `openspec instructions`, runs
  `spec_lint` and shows you the diff; once the user approves, commit it as its **own commit** in the **same PR**:
  `<tag> docs(spec): <what changed>` — spec and code never in one commit. New tasks it finds are not written into
  `tasks.md`: list them under *Pending decisions* so the user adds them with `/eng:epic` after merge.

## 5. Definition of done (PR size + fresh-eyes pre-review, once per PR)
Run the `dod` skill — gates, the PR size check (split if over budget) and, once for the whole PR, the `pre-reviewer`
agent: the reviewers' checklist read by an agent that didn't write the code. Fix what it finds before opening the
PR: every finding fixed here is one the review round doesn't raise.

## 6. Commit, push, draft PR linked to the issue
- Every commit message starts with the tag: `<tag> <type>(<scope>): <summary>` — e.g. `[BUG-10] fix(refunds): handle null total`.
- `git push -u origin <branch>`
- Write the body following the project's `.github/pull_request_template.md` (create it from the structure below if missing):
  ```
  Closes #<n>
  Part of milestone: <milestone title>        (and/or "Part of #<epic>" in epic mode)

  ## Summary
  ## Acceptance criteria                       one item per criterion from step 2
  - [x] <criterion> — `<TestClass#test name>`  checked ONLY when a passing test proves it
  - [ ] <criterion>                            unchecked = not done or not proven
  ## Definition of Done                        the template's items; check each from the real DoD results
  ## Out of scope                              from the plan: "<item> → task <key>" (or "None")
  ## Pending decisions                         "- [ ] <question> (who decides)" or "None"
  ## How it was verified
  ```
- `gh pr create --draft --base <base> --title "$(SYNC title --issue <n> --type <type> --title "<ticket title without its 1.2 key>")" --body-file <file> --milestone "<milestone title>" --label task --label "change:<change>"`
  (`Closes #<n>` links the PR to the issue — it shows under the issue's *Development* and closes it on merge.)

## 7. One review round on the PR
**Fresh context first:** everything the review needs is on disk (plan, ledger, PR), so tell the user to `/clear`
and run `/eng:review <PR#>` — the implementation conversation only adds tokens to every review turn. After the
checkpoint, suggest `/clear` again before the fixes: `/eng:review <PR#>` resumes from the ledger.
Follow `${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md` for this PR — one round with every reviewer, the checkpoint,
your chosen fixes confirmed by gates + self-check; more rounds only if the user asks with `--max-rounds` (depth from
`--depth`, else triage and the project minimum — `standard` by default: every dedicated reviewer runs). It **stops
after the review round** to show the findings and ask which to fix; continue the task only after the user answers. Pass `--auto` only if the user asked for an
unattended run. Remediation commits also start with `<tag>`. Questions the review raises that need a
person go into *Pending decisions*.

## 8. Finish
- Update the PR body (`gh pr edit <pr> --body-file <file>`): check every acceptance criterion and DoD item that is now
  proven; leave the rest unchecked — never check something without evidence.
- **Everything checked and review exited clean** → `gh pr ready <pr>`; the `PR checklist` CI job re-verifies it.
  Post ONE short comment: verdict, rounds, findings fixed/declined, ledger path.
- **Anything unchecked** (pending decision, unproven criterion, review escalation) → keep the PR as **draft** and tell
  the user exactly which items are open and who needs to decide. The CI job lists them on the PR too.
- Report: PR link, verdict, open items. **Never merge.** Suggest: merge when happy, then `/clear` and `/eng:task next`.
- **Last ticket of the change** (no other open ticket in the milestone): tell the user to run `/eng:retro` after
  merging — recurring problem classes become lint rules, `learned.md` lines or *Patterns* before the next change.

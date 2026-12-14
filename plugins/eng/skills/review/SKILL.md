---
name: review
description: One review round per PR (all reviewers), checkpoint, fix the chosen findings, confirm with gates + self-check. More rounds only on request.
disable-model-invocation: true
argument-hint: "[PR# | base branch] [--depth standard|thorough|quick] [--max-rounds N (default 1)] [--auto]"
---

# Review cycle

Two roles, never mixed:
- **Reviewers** = fresh subagents launched each round by following `${CLAUDE_PLUGIN_ROOT}/skills/review-once/SKILL.md`
  (read that file; do not re-explain it). They raise findings; they never edit code.
- **Author** = this session. It remediates findings; it never marks its own fix as verified — the next round does.

## Resume after /clear
Start by reading the ledger. If its last round has a checkpoint decision and chosen IDs still OPEN, resume at
remediation of those IDs — don't start a new round. If the fixes are done but not confirmed, resume at the gates +
self-check. Only with nothing pending does `/eng:review` start a new round.

## Severity and finding types

| Severity | Code | Meaning | Must be resolved to exit? |
|----------|------|---------|---------------------------|
| 🔴 BLOCKER | `BLK` | Broken build/tests, missing or wrong requirement, **missing tests for a requirement**, TDD not followed, security vulnerability, leaked secret, data loss risk | Yes — fixed |
| 🟠 MAJOR | `MAJ` | Bug in an edge case, serious performance problem at expected scale, broken architecture rule (concrete dependency in domain, duplicated logic), silent failure | Yes — fixed |
| 🟡 MINOR | `MIN` | Naming, comments, small inefficiency, missing edge-case test for non-critical path | Yes — fixed OR declined with a written reason |
| 💡 SUGGESTION | `S` | Optional improvement / alternative approach | No — accept or decline with reason |
| ❓ QUESTION | `Q` | Reviewer needs clarification; may hide a bug | Yes — answered (and converted to a finding if the answer reveals a problem) |

### Finding IDs: `R<round>-<code>-<n>`
- `R1-BLK-3`, `R1-MAJ-7`, `R2-MIN-12`, `R1-Q-4`, `R1-S-9` — round raised · code from the table · number.
- `<n>` is one running counter per ledger across all codes, so the number alone is unique (`R1-BLK-3` and `R1-Q-3`
  never both exist).
- IDs never change. If a finding's severity or type changes (a question reveals a bug, a MINOR turns out MAJOR),
  mark the old row `SUPERSEDED → <new ID>` and raise a new ID with the new code, e.g. `R1-Q-4` → `R2-MAJ-15`.
  Its fingerprint and `Seen` count carry over.
- Use the full ID everywhere: ledger, reports, PR comments, commit messages.

**Recurrence tracking (prevents loops).** Each finding has a *fingerprint*: `<file or component> · <problem class>`
(e.g. `DatabaseConfig · credential leak in JDBC URL`). Before adding a finding, match it against EVERY ledger row,
whatever its status, by fingerprint — not by exact wording or line number. A match reuses the existing ID, is marked
REOPENED, and increments its `Seen` count. A variant of the same problem (another URL format, another endpoint)
is the same fingerprint, not a new finding.

## The ledger (single source of truth)
Location: `openspec/changes/<change>/reviews/<branch-name>/ledger.md` if an OpenSpec change is active, otherwise
`.reviews/<branch-name>/ledger.md` (one ledger per branch/PR, so per-task PRs never share one). Create it in round 1; append every round; never delete history.

```markdown
# Review ledger — <change / PR> (base: <base>)

## Round 1 — <date> — scope: FULL — changed lines: <from the packet> — verdict: REQUEST CHANGES
| ID | Fingerprint | Area | Location | Finding | Seen | Status | Resolution |
|----|-------------|------|----------|---------|------|--------|------------|
| R1-BLK-1 | RefundService · missing test for requirement | requirements | — | R3 "refund over limit returns 422" has no test | 1 | VERIFIED | test `rejects refund above limit` + fix (abc123) |
| R1-MIN-2 | Foo · unclear name | quality | Foo.kt:42 | rename `proc` | 1 | DECLINED | public API, rename in separate change |
| R1-Q-3 | RefundRepository · unbounded query | perf | Repo.kt:88 | expected row count per tenant? | 1 | SUPERSEDED → R2-MAJ-4 | answer: unbounded — needs pagination |

## Round 2 — <date> — scope: TARGETED — verdict: APPROVE
| R2-MAJ-4 | RefundRepository · unbounded query | perf | Repo.kt:88 | findAll loads every refund | 1 | VERIFIED | paginated, test `pages refunds` (def456) |

Statuses: OPEN → FIXED (self-verified) [single round] · FIXED (author) → VERIFIED / REOPENED (next round) · DECLINED · ANSWERED · DEFERRED → #<issue> · SUPERSEDED → <ID>
```

## Default: one review round per PR (`--max-rounds 1`)
Review once with every reviewer (round 1, scope FULL) → checkpoint → fix the chosen findings → confirm the fixes with
the deterministic gates and the `self-check` skill — **no second AI review round**. The author marks each fixed item
`FIXED (self-verified)` with the commit ref; the PR's human reviewer gives the final approval.
Re-review rounds (the loop below) run only when the user passes `--max-rounds N` with N > 1.

## Loop (rounds 2+ only with `--max-rounds N` > 1)

### Round N — Review
1. Run one review-once round with the scope chosen below and the ledger path. Round 1 uses `--depth` (or the packet's
   suggestion) at scope FULL; later rounds build the packet with `--since <last reviewed commit>` so reviewers
   read only the remediation diff.
2. Reviewers must: (a) verify every FIXED item → VERIFIED or REOPENED (with reason), (b) check for regressions
   introduced by the fixes, (c) raise new findings with severity, (d) NOT re-raise DECLINED/ANSWERED items
   unless the code changed in a way that makes them relevant again.
3. Append the round's table to the ledger, under a header `## Round <N> — <date> — scope: <S> — changed lines: <from the packet> — verdict: <V>`
   (`/eng:retro` uses it to measure first-round quality). If exit criteria are met → go to **Exit**.

### Round N — Checkpoint (mandatory unless the user passed `--auto`)
**Never start remediation on your own.** After every review round:
1. Show the round report in the review-once layout — the **Coverage** section, then every finding in the one table
   `| # | Sev | ID | Area | Location | Finding | Proposed fix |` with the severity icons (🔴 🟠 🟡 💡 ❓), sorted by
   severity. Never prose, never "found some issues", never another layout.
2. **Always** ask with the AskUserQuestion tool (in text only when the tool is missing, as a numbered list to answer
   with a number) and **end your turn**. Never ask the user to type IDs — every choice is a click:
   1. **Fix all** — every finding in this PR: 🔴 🟠 🟡 💡, and answer every ❓.
   2. **Fix the recommended set (Recommended)** — your recommendation, with its IDs in the option's description
      (e.g. "R1-BLK-1, R1-MAJ-2…R1-MIN-7; skip R1-S-8, R1-S-9: cosmetic"). Normally 🔴 🟠 🟡 and ❓, plus 💡 that are
      cheap and clearly better; say in a few words why anything is left out.
   3. **Fix 🔴 and 🟠 only** — and answer every ❓; the rest stays open.
   4. **Stop here** — leave the ledger as is; report what is still open.
   The tool's "Other" box lets the user list IDs if they want — never require it.
   **Follow-up candidates** — when there are any, add a second question in the same AskUserQuestion call with
   `multiSelect: true`: one option per candidate (up to 4, label = ID, description = the reason), unticked = fix it
   here. Only findings that fit:
   the fix belongs to another ticket or section; it needs a new module, config option, workflow or dependency
   outside this ticket's scope; or it waits on a product decision nobody can make now. Everything else is
   fixed here. **Never create a follow-up on your own** —
   each one needs the user's explicit confirmation ("R1-MIN-5 → follow-up? needs a retry config outside this ticket").
   Confirmed → write their IDs and ledger rows to a file, then
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/github_sync.py" followup --change openspec/changes/<change> --title
   "Deferred findings from PR #<pr>" --body-file <file> --pr <pr>` (labels `follow-up` + `change:<change>`, milestone,
   recorded in github.json — so `/eng:task next`, `/eng:status` and the archive gate see it). No change (lite path)
   → `gh issue create --label follow-up`. Link it from the PR; the rows become `DEFERRED → #<n>`. Not confirmed →
   fix it here or the user declines it.
3. Do not edit any file until the user answers. Record the decision in the ledger under the round
   (`Decision: fix R1-BLK-1, R1-MAJ-2; declined R1-MIN-3 (user: out of scope)`). User-declined items are
   `DECLINED (user)`; a declined BLK/MAJ means exit criteria cannot be met — say so, and end as `STOPPED BY USER`.
4. No user available (scheduled/unattended run) and no `--auto` → stop after the report; never fix unasked.
`--auto` (only when the user asked for it) skips this checkpoint, fixing BLK, MAJ, Q and MIN in this PR; it never creates follow-ups — candidates are listed in the report for the user to confirm. Stop conditions still apply.

### Round N — Remediation (author) — only the IDs the user chose
Work through the chosen findings in order BLOCKER → MAJOR → QUESTION → MINOR → SUGGESTION.

**Every BLOCKER/MAJOR gets a fix brief before any edit** — the flagged line is where the problem showed, rarely where
it lives. Write it in the ledger under `## Fix briefs` → `#### <ID>`:
```markdown
#### R1-MAJ-2
- Fails when: <input/state> → <wrong outcome>; expected <correct outcome>   (the reviewer's scenario, made concrete)
- Root cause: <why the code allowed it — ask "why" until you reach where the rule SHOULD be enforced>
- Same class elsewhere: <every other place in the change/module with this problem class, or "none — searched <how>">
  (start from the packet's *Impact* list and `graphify affected "<Symbol>"` when a graph exists)
- Fix site: <the ONE place that enforces it for all callers: shared validator, type/constructor, port, query builder>
- Tests: `<reviewer's scenario>` (failed first: yes), `<a variant: other input/endpoint/path>` (failed first: yes)
- Previous fix missed: <only when Seen ≥ 2 — why the last fix didn't hold>
```
Then: write both tests and show them failing → fix at the fix site (and every place in *Same class elsewhere*) →
show them passing → re-read the finding and confirm each claim in it is addressed. A finding you cannot reproduce
with a failing test is not understood yet — ask the user or the reviewer's text, never guess-fix.
Before marking any BLK/MAJ FIXED run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fix_brief_check.py" <ledger>`; it must exit 0.

- **Bugs / missing behaviour / missing tests:** TDD — write a failing test that reproduces the finding, show it fail,
  fix, show it pass (`tdd`, `${CLAUDE_PLUGIN_ROOT}/skills/tdd/SKILL.md`). Never weaken an existing test to resolve a finding.
- **Questions:** answer from code/spec. If the answer needs a product or business decision, ask the user and pause the loop.
  If the answer reveals a problem, convert it into a new finding with a severity.
- **Minor / suggestions:** fix, or DECLINE with a concrete reason (scope, trade-off, conflicts with spec). No silent ignores.
  **Minor-fix rule:** keep a MIN/S fix to what the finding needs. If it turns out to need a new module, config option,
  logging channel, workflow or dependency, stop and ask: fix it here anyway, or propose it as a follow-up (created only
  on confirmation). New code added by fixes is where later rounds find new problems, so it gets the same TDD and gates.
- **Disagreement on a BLOCKER/MAJOR:** do not decline it yourself — write your reasoning in the ledger and ask the user to decide.
- Commit per finding or per logical group, ticket tag first: `[TASK-44] fix(review): R1-BLK-1 add refund limit test and validation`.
  When the fixes are done and the gates are green, `git push` — no commit stays local after the review fixes (the Stop
  hook won't let a turn end with unpushed commits once the branch is on GitHub).
- Run the gates (build, tests, lint) after remediation. Mark items FIXED with commit refs.

### Choose the next round's scope
| Highest severity fixed this round | Next round | Reviewers (cost) |
|-----------------------------------|------------|------------------|
| Any 🔴 BLOCKER, or fixes touched > ~30% of the diff, or new files/ports added | **FULL** | same set as round 1 |
| 🟠 MAJOR | **TARGETED** | `correctness-reviewer` (+ `risk-reviewer --focus <area>` for security/performance fixes), remediation diff only |
| Only 🟡 MINOR / 💡 / ❓ | **VERIFY** | `correctness-reviewer --focus requirements` + `fix-verifier`, remediation diff only |
| Nothing changed (all declined/answered) | — | no new round |

Gates (build, tests, lint) run in EVERY round — failing or missing tests are always a 🔴 BLOCKER.
If `fix-verifier` returns `ESCALATE: TARGETED`, run a TARGETED round instead of exiting.

**Token hygiene:** the ledger + packet carry all state between rounds. Do not paste earlier rounds' reports back
into the conversation; reference the ledger. If the session is long before starting, suggest `/clear` first.

## Exit criteria — single round (default)
- [ ] Build, full test suite, lint and the `self-check` pass after remediation.
- [ ] `fix_brief_check.py <ledger>` exits 0 (every fixed BLK/MAJ has its brief and a test that failed first).
- [ ] Every finding the user chose is `FIXED (self-verified)` with a commit ref; every Q is answered.
- [ ] BLOCKER/MAJOR findings the user chose not to fix stay `OPEN` and are listed in the PR's *Pending decisions*
      (so the PR stays draft until someone decides) — never silently dropped.
- [ ] PR body: `Closes #n`, and every *Acceptance criteria* / *Definition of Done* item checked with evidence.

## Exit criteria — multi-round (`--max-rounds N` > 1; all must hold)
- [ ] Build, full test suite and lint pass on the final commit.
- [ ] `correctness-reviewer`'s requirements table in the final round: every requirement ✅ Done — no Missing, Partial, Wrong or Untested.
- [ ] No OPEN or REOPENED BLOCKER, MAJOR or QUESTION. Every MINOR is VERIFIED or DECLINED with reason.
- [ ] Every FIXED item from the last remediation has been VERIFIED by a reviewer (the author cannot self-verify).
- [ ] When reviewing a PR: its body links the issue (`Closes #n`) and every *Acceptance criteria*, *Definition of Done*
      and *Pending decisions* item is checked with evidence. Unchecked items are reported as open, not as passed.

## Stop conditions
- Default **1 round**; with `--max-rounds N`, at most N. If reached, stop and report what is still open and why it keeps recurring.
- A fingerprint seen for the **2nd time** (reopened or re-raised) → the author fixes the *root cause* across all
  variants, not the reported example, and states which variants the fix covers.
- A fingerprint seen for the **3rd time** → STOP. Do not attempt another fix. Report to the user: the finding,
  the attempts so far, why each failed, and options. The approach needs a human decision.
- **Blocked remediation** — a hook, permission rule or tool error blocks the same fix step twice → STOP and ask.
  Never reword, split or obfuscate content to get past a guard (e.g. the secret guard); the block itself is the
  information. Record it in the ledger as `BLOCKED: <tool> — <message>`.
- Never exit by lowering severities, deleting ledger rows, or skipping reviewers.

## Exit report
```
Review complete — <N> round(s) — verdict: READY FOR HUMAN REVIEW / BLOCKED
Findings: <total> raised · <fixed> fixed (self-verified / verified) · <declined> declined · <answered> answered
Open (if blocked): <IDs + one line each>
Ledger: <path>
```

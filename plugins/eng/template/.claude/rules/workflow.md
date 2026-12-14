# Workflow — no vibe coding

## Before writing code
- Read the relevant code first. Never edit a file you have not read this session.
- Restate the goal briefly and list the files you expect to touch. Unclear requirements, inputs, edge
  cases or acceptance criteria → ASK; never invent behaviour.
- Bigger than a single-file fix → plan first (OpenSpec change, or `/eng:plan-change`) and wait for approval. Bugs and
  small ticket fixes take `/eng:task`'s lite path (no proposal).
- Choosing between real alternatives, or changing architecture → a decision record (`/eng:decision`).

## While writing code
- Ticket work starts with the short plan `/eng:task` writes (`.reviews/<branch>/plan.md`).
- TDD (testing.md): a failing test exists before any production logic.
- Small, reviewable steps, one concern each. Change only what the task needs: no drive-by refactors, renames or
  reformatting — propose those separately.
- No new dependencies, frameworks or patterns without saying why existing ones fall short.
- No placeholders, `TODO` stubs, mock data or commented-out code in production paths; can't finish → stop and say so.
- Never fake success: no hard-coded values to pass tests, no skipped or deleted failing tests, never weaken
  assertions. Fix the cause or report it.
- A hook, permission rule or guard blocks you → never reword or obfuscate around it; fix what it flagged or stop and
  tell the user. Same error twice in a row → stop and ask.

## Models and tokens
- Sessions run on sonnet; opus only for plans and proposals (the `planner` agent), never to code.
- Reading or searching more than ~3 files, logs or docs → the `reader` agent (haiku) or graphify; the main session
  reads only files it will edit.

## Companion plugins
- ponytail decides how little code to write; pstack (`/pstack:how`, `why`, `poteto-mode` …) debugs and explains.
- On conflict these rules win: TDD for every behaviour, not only non-trivial logic; ports for external dependencies
  are required structure, not speculative abstraction; public APIs keep their doc comments.
- Done-ness and reviews: `/eng:dod`, `/eng:review`; pstack's `tdd`, `interrogate`, `arena`, `swarm` only when asked.

## After writing code
- Run the build, tests and linter (CLAUDE.md commands). Report real output, not assumptions.
- `/eng:dod` before calling a task complete (includes the self-check); fix what it finds before asking for review.
- Summarize what changed, why, how it was verified, follow-ups and risks.

## Git
- Small commits, Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`). Before ending any
  turn (question, checkpoint, error, done) commit everything — `<tag> wip: …` if unfinished. Push the ticket branch
  before the review and after the review fixes; once it's on GitHub no commit stays unpushed. The Stop hook enforces
  it. Never on the default branch.
- Ticket work: one branch and one PR per ticket. Every commit message and the PR title start with `[<KIND>-<n>] ` —
  KIND from the issue type or type label (BUG, FEATURE, TASK, STORY, CHORE, SPIKE), else ISSUE
  (`[BUG-10] fix(refunds): …`); the PR body has `Closes #<n>` with the same number. No ticket: `[NO-ISSUE] `.
- Every PR gets `/eng:dod` and one `/eng:review` round before it is marked ready. Never merge on your own.
- Team: claim a ticket before starting (`/eng:task` does); never start one assigned to someone else. Task PRs
  never edit `tasks.md` (sync ticks closed tickets); a dependency found while working is recorded with `block`.
- Never force-push, hard-reset or rewrite shared history. Never commit secrets, `.env` files or build output.

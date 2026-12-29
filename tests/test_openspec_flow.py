"""Guards how ticket work treats OpenSpec: change artifacts are read-only; gaps go through the planner's amend mode."""

from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/eng"
TASK = (PLUGIN / "skills/task/SKILL.md").read_text()
PLANNER = (PLUGIN / "agents/planner.md").read_text()
DECISION = (PLUGIN / "skills/decision/SKILL.md").read_text()
SPEC = (PLUGIN / "skills/spec/SKILL.md").read_text()
ROUTER = (PLUGIN / "skills/router/SKILL.md").read_text()


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def test_change_artifacts_are_read_only_during_a_ticket():
    rule = section(TASK, "## When the spec has a gap")
    assert "read-only" in rule
    for artifact in ("proposal.md", "design.md", "specs/", "tasks.md"):
        assert artifact in rule


def test_gaps_are_classified_and_never_guessed():
    rule = section(TASK, "## When the spec has a gap")
    assert "/eng:decision" in rule                      # technical choice → ADR
    assert "Pending decisions" in rule and "stop" in rule.lower()  # product/scope → ask
    assert "mode: amend" in rule                         # spec wrong → planner amend


def test_amend_is_its_own_commit_in_the_ticket_pr_and_never_touches_tasks():
    rule = section(TASK, "## When the spec has a gap")
    assert "own commit" in rule and "same PR" in rule
    amend = section(PLANNER, "## Mode `amend`")
    assert "openspec instructions" in amend and "spec_lint" in amend
    assert "diff" in amend and "approv" in amend
    assert "never edits `tasks.md`" in amend


def test_decision_records_are_linked_from_the_pr_not_design_md_during_a_ticket():
    assert "Link it from the change's `design.md`" not in DECISION
    assert "PR body" in DECISION
    assert "--before-archive" in DECISION


def test_before_archive_links_the_change_decisions_into_design():
    archive = section(SPEC, "## `--before-archive`")
    assert "decisions.py" in archive and "design.md" in archive


def test_router_sends_spec_gaps_to_the_planner_amend_mode():
    row = next(line for line in ROUTER.splitlines() if "mode: amend" in line)
    assert "opus" in row


# --- v4.5: follow-ups stay tracked with their change --------------------------------------------

REVIEW = (PLUGIN / "skills/review/SKILL.md").read_text()
STATUS = (PLUGIN / "skills/status/SKILL.md").read_text()


def test_deferred_findings_open_a_tracked_followup_not_a_bare_issue():
    deferral = next(line for line in REVIEW.splitlines() if "github_sync.py" in line and "followup" in line)
    following = REVIEW[REVIEW.index(deferral) - 200:][:800]
    assert "github_sync.py" in following and "followup" in following
    # A bare issue only when there is no change to track it with (lite path).
    assert "gh issue create" not in following.split("No change (lite path)")[0]


def test_task_next_and_status_know_about_followups():
    pick = section(TASK, "## 2. Pick the ticket")
    assert "follow-up" in pick.lower()
    assert "follow-up" in STATUS.lower()


def test_archive_is_gated_on_open_followups():
    archive = section(SPEC, "## `--before-archive`")
    assert "followups" in archive and "--fail-open" in archive
    for outcome in ("fixed", "moved", "accepted"):
        assert outcome in archive.lower()


# --- v4.8: fix in the same PR first; a follow-up only when it's worth it, and only once confirmed ---

def checkpoint() -> str:
    return REVIEW.split("### Round N — Checkpoint", 1)[1].split("\n### ", 1)[0]


def test_recommended_choice_fixes_everything_in_this_pr():
    import re
    options = [line for line in checkpoint().splitlines() if re.match(r"\s+\d\. \*\*", line)]
    # v4.12: "Fix all" comes first, the recommended set second — both fix in this PR.
    assert "Fix all" in options[0] and "in this PR" in options[0]
    assert "(Recommended)" in options[1]
    assert not any("ticket the minors" in option.lower() for option in options)


def test_followups_are_proposed_with_a_reason_and_created_only_after_confirmation():
    text = checkpoint()
    assert "Follow-up candidates" in text
    assert "explicit confirmation" in text and "never create" in text.lower()
    for reason in ("another ticket", "new module", "product decision"):
        assert reason in text
    assert "size budget" not in text  # v4.11: no PR line budget


def test_auto_mode_never_creates_followups():
    auto = next(line for line in REVIEW.splitlines() if line.startswith("`--auto`"))
    assert "never creates follow-ups" in auto


def test_minor_fix_rule_no_longer_defers_on_its_own():
    rule = REVIEW.split("**Minor-fix rule:**", 1)[1].split("\n- **", 1)[0]
    assert "DEFERRED" not in rule
    assert "ask" in rule.lower()


# --- v4.13: nothing in an eng project steers to /opsx:apply --------------------------------------

def test_template_claude_md_says_not_to_use_opsx_apply():
    claude_md = (PLUGIN / "template/CLAUDE.md").read_text()
    assert "Never run or suggest `/opsx:apply`" in claude_md


def test_router_turns_apply_requests_into_epic_and_tasks():
    row = next(line for line in ROUTER.splitlines() if "/opsx:apply" in line)
    assert "/eng:epic" in row and "/eng:task" in row

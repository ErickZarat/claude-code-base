"""v5.0: commits and PRs say where the work comes from — a ticket, a plan, a decision or upkeep."""

from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/eng"


def skill(name: str) -> str:
    return (PLUGIN / f"skills/{name}/SKILL.md").read_text()


def test_workflow_rule_lists_every_source_tag():
    rule = (PLUGIN / "template/.claude/rules/workflow.md").read_text()
    for tag in ("[<KIND>-<n>]", "[PLAN:<change>]", "[ADR-<n>]", "[MAINT]", "[NO-ISSUE]"):
        assert tag in rule


def test_openspec_lifecycle_commits_are_tagged_with_the_plan():
    assert "[NO-ISSUE]" not in skill("epic")
    assert skill("epic").count("[PLAN:<change>]") >= 2
    archive = skill("spec").split("## `--before-archive`", 1)[1]
    assert "[PLAN:<change>]" in archive


def test_plan_change_decision_setup_and_retro_use_their_tags():
    assert "[PLAN:<slug>]" in skill("plan-change")
    assert "[ADR-<n>]" in skill("decision")
    setup = skill("setup")
    assert "[MAINT]" in setup and "--hook-type commit-msg" in setup
    assert "[MAINT]" in skill("retro")


def test_no_skill_uses_no_issue_except_as_a_last_resort():
    for path in PLUGIN.glob("skills/*/SKILL.md"):
        for line in path.read_text().splitlines():
            if "[NO-ISSUE]" in line:
                assert "last resort" in line.lower(), f"{path.parent.name}: {line.strip()}"

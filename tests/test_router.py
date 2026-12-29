"""Guards the router: plain messages reach the right skill, plans/proposals run on opus, nothing else picks opus alone."""

import re
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/eng"
ROUTER = PLUGIN / "skills/router/SKILL.md"
PLANNER = PLUGIN / "agents/planner.md"
TASK = PLUGIN / "skills/task/SKILL.md"


def frontmatter(path: Path) -> dict:
    block = path.read_text().split("---")[1]
    return dict(line.split(": ", 1) for line in block.strip().splitlines() if ": " in line)


def manual_skills() -> list[str]:
    return sorted(
        skill.parent.name for skill in PLUGIN.glob("skills/*/SKILL.md")
        if frontmatter(skill).get("disable-model-invocation") == "true"
    )


def test_router_is_model_invocable_with_a_short_description():
    meta = frontmatter(ROUTER)
    assert meta.get("disable-model-invocation") != "true"
    assert len(meta["description"]) < 200


def test_router_reaches_every_manual_eng_skill():
    text = ROUTER.read_text()
    missing = [name for name in manual_skills() if f"/eng:{name}" not in text]
    assert missing == [], f"router cannot dispatch to: {missing}"


def test_router_covers_the_companion_tools():
    text = ROUTER.read_text()
    for target in ("/opsx:propose", "/pstack:how", "/pstack:poteto-mode", "/ponytail-review", "graphify query"):
        assert target in text


def test_proposals_and_plans_run_on_opus_through_the_planner():
    router = ROUTER.read_text()
    assert re.search(r"planner.*opus", router, re.IGNORECASE)
    task_plan = TASK.read_text().split("## 3b.")[1].split("## 4.")[0]
    assert "planner" in task_plan and "opus" in task_plan


def test_router_never_picks_opus_on_its_own_for_other_work():
    text = ROUTER.read_text().lower()
    assert "ask before any other opus" in text


def test_expensive_routes_are_confirmed_first():
    text = ROUTER.read_text().lower()
    for expensive in ("/eng:review", "/eng:epic"):
        assert expensive in text
    assert "confirm" in text


def test_planner_uses_the_openspec_cli_and_the_graph():
    text = PLANNER.read_text()
    assert "openspec instructions" in text and "openspec status" in text
    assert "graphify" in text
    assert frontmatter(PLANNER)["model"] in ("sonnet", "haiku")  # opus only per call


# --- v4.2: model per kind of work — sonnet by default, opus to plan, haiku to read ------------------

def test_template_sessions_default_to_sonnet():
    import json
    settings = json.loads((PLUGIN / "template/.claude/settings.json").read_text())
    assert settings["model"] == "sonnet"


def test_reader_agent_reads_on_haiku_and_cannot_edit():
    meta = frontmatter(PLUGIN / "agents/reader.md")
    assert meta["model"] == "haiku"
    tools = {tool.strip() for tool in meta["tools"].split(",")}
    assert not tools & {"Write", "Edit", "NotebookEdit"}


def test_workflow_rule_sends_broad_reading_to_the_reader():
    rule = (PLUGIN / "template/.claude/rules/workflow.md").read_text()
    assert "reader" in rule and "haiku" in rule


def test_router_answers_code_questions_with_the_reader():
    assert re.search(r"`reader` agent.*haiku", ROUTER.read_text())


# --- v4.3: cheaper skills, fewer descriptions per request, fresh context between phases ----------

SKILL_MODELS = {"decision": "sonnet", "spec": "sonnet", "epic": "sonnet", "retro": "sonnet", "status": "haiku"}
NOW_MANUAL = ("tdd", "interface-first-design", "secure-self-review", "plan-change")


def test_skills_pin_a_cheaper_model():
    for skill, model in SKILL_MODELS.items():
        assert frontmatter(PLUGIN / f"skills/{skill}/SKILL.md").get("model") == model, skill


def test_skills_duplicated_by_the_rules_are_manual_only():
    for skill in NOW_MANUAL:
        assert frontmatter(PLUGIN / f"skills/{skill}/SKILL.md").get("disable-model-invocation") == "true", skill


def test_skills_follow_manual_skills_by_path_not_by_invocation():
    for skill in ("task", "review", "dod"):
        text = (PLUGIN / f"skills/{skill}/SKILL.md").read_text()
        for manual in NOW_MANUAL:
            for mention in re.findall(rf"`{manual}`[^\n]*", text):
                assert "SKILL.md" in mention or "/eng:" in mention, f"{skill}: {mention}"


def test_router_does_not_send_decisions_to_opus():
    row = next(line for line in ROUTER.read_text().splitlines() if "decision" in line and line.startswith("|"))
    assert "sonnet" in row and "opus" not in row


def test_task_suggests_a_fresh_context_before_review_and_before_fixes():
    task = TASK.read_text()
    assert task.count("/clear") >= 2
    review = (PLUGIN / "skills/review/SKILL.md").read_text().lower()
    assert "after /clear" in review and "resume" in review


WORKFLOW_ESSENTIALS = (
    "Never edit a file you have not read", "ASK", "OpenSpec change", "lite path", "decision",
    "failing test", "drive-by", "dependencies", "TODO", "fake success", "weaken", "obfuscate", "twice",
    "sonnet", "opus", "planner", "reader", "haiku", "ponytail", "pstack", "doc comments", "interrogate",
    "Report real output", "/eng:dod", "Conventional Commits", "[<KIND>-<n>]", "ISSUE", "Closes #<n>",
    "[NO-ISSUE]", "Never merge", "claim", "tasks.md", "block", "force-push", "secrets",
    "push", "wip", "Stop hook", "default branch", "before the review", "after the review fixes",
)


def test_workflow_rule_is_condensed_without_losing_rules():
    rule = (PLUGIN / "template/.claude/rules/workflow.md").read_text()
    missing = [phrase for phrase in WORKFLOW_ESSENTIALS if phrase not in rule]
    assert missing == []
    assert len(rule.split()) < 580  # was 654 words (counted the same way) before v4.3


# --- v4.6: opus plans only where they pay off; fresh context after planning ----------------------

def plan_step() -> str:
    return TASK.read_text().split("## 3b.")[1].split("## 4.")[0]


def test_opus_planner_only_for_medium_or_larger_section_tickets():
    step = plan_step()
    assert "~250" in step and "opus" in step
    for small_work in ("lite path", "follow-up", "under ~250"):
        assert small_work in step.lower()
    assert "sonnet" in step


def test_every_ticket_plan_is_written_to_plan_md():
    assert plan_step().count(".reviews/<branch>/plan.md") >= 2


def test_task_suggests_clear_after_the_plan_and_resumes_from_it():
    task = TASK.read_text()
    assert task.count("/clear") >= 3
    assert "resume" in plan_step().lower()


def test_router_mentions_when_ticket_plans_use_opus():
    row = next(line for line in ROUTER.read_text().splitlines() if line.startswith("| to work on the next"))
    assert "M+" in row

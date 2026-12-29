"""v4.11: the 600-line PR budget is gone everywhere — no script, no gate, no rule, no warning."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/eng"


def test_pr_size_script_is_gone():
    assert not (PLUGIN / "scripts/pr_size.py").exists()


def test_no_budget_left_in_skills_agents_rules_or_templates():
    places = [*PLUGIN.glob("skills/*/SKILL.md"), *PLUGIN.glob("agents/*.md"), *PLUGIN.glob("template/**/*.md"),
              PLUGIN / "openspec/config-rules.yaml", PLUGIN / "scripts/spec_lint.py", ROOT / "README.md"]
    offenders = [str(path.relative_to(ROOT)) for path in places
                 if any(term in path.read_text() for term in ("pr_size", "size budget", "~600", "PR_LINE_BUDGET", "over budget", "PR size"))]
    assert offenders == []

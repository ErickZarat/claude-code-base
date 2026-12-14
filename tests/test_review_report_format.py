"""v4.12: findings always shown the same way — one table, severity icons — and the checkpoint is a click, not typing."""

from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/eng"
REVIEW = (PLUGIN / "skills/review/SKILL.md").read_text()
REVIEW_ONCE = (PLUGIN / "skills/review-once/SKILL.md").read_text()

FINDINGS_HEADER = "| # | Sev | ID | Area | Location | Finding | Proposed fix |"
ICONS = ("🔴", "🟠", "🟡", "💡", "❓")


def checkpoint() -> str:
    return REVIEW.split("### Round N — Checkpoint", 1)[1].split("\n### ", 1)[0]


def test_report_uses_one_fixed_findings_table_with_icons():
    assert FINDINGS_HEADER in REVIEW_ONCE
    for icon in ICONS:
        assert icon in REVIEW_ONCE.split("## 6. Report", 1)[1]
    assert "same format every round" in REVIEW_ONCE


def test_checkpoint_shows_that_table_and_always_asks_with_clickable_options():
    text = checkpoint()
    assert FINDINGS_HEADER in text
    assert "AskUserQuestion" in text and "never ask the user to type ids" in text.lower()


def test_fix_all_is_the_first_option_then_the_recommendation():
    import re
    options = [line.strip() for line in checkpoint().splitlines() if re.match(r"\s+\d\. \*\*", line)]
    assert options[0].startswith("1. **Fix all**")
    assert "(Recommended)" in options[1] and "IDs" in options[1]
    assert any("Stop here" in option for option in options)


def test_followups_are_confirmed_by_ticking_not_typing():
    text = checkpoint()
    assert "multiSelect" in text and "follow-up" in text.lower()

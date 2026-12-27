"""Tests for the interlock-brief target of skills/integration/to-openspec."""
from __future__ import annotations

import importlib.util
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "integration" / "to-openspec"
SCRIPT = SKILL / "scripts" / "to_openspec.py"
EXAMPLE_WS = SKILL / "examples" / "input" / "requirements"
BRIEF_NAME = "explore-add-voucher-redemption-20261103-000000.md"
EXAMPLE_BRIEF = SKILL / "examples" / "expected-output" / "interlock" / BRIEF_NAME
TEMPLATE = SKILL / "assets" / "interlock" / "explore-brief.md"


def _load():
    spec = importlib.util.spec_from_file_location("to_openspec", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


to = _load()


def _generate(tmp_path, capsys):
    """The example brief's command, run on a copy of the example input."""
    shutil.copytree(EXAMPLE_WS, tmp_path / "requirements")
    code = to.main(["add-voucher-redemption", "--ids", "R-040,R-041,R-042,R-085,R-100", "--target",
                    "interlock-brief", "--skip-blocked", "--date", "2026-11-03",
                    "--workspace", str(tmp_path / "requirements"), "--out", str(tmp_path)])
    assert code == 0, capsys.readouterr().err
    return (tmp_path / ".claude" / "handoff" / BRIEF_NAME).read_text(encoding="utf-8")


def _headings(text):
    """Level-2 headings outside fenced blocks."""
    found, fence = [], 0
    for line in text.splitlines():
        ticks = len(line) - len(line.lstrip("`"))
        if fence:
            if ticks >= fence and not line.strip("`").strip():
                fence = 0
        elif ticks >= 3:
            fence = ticks
        elif line.startswith("## "):
            found.append(line[3:].strip())
    return found


def _copy_rule(text):
    direction = text.split("\n## Recommended Direction\n", 1)[1]
    return [line for line in direction.splitlines() if re.match(r"\d+\. ", line)][:7]


def _without_why(text):
    """The brief's lines without the ``Draft:`` line, with the Why paragraph masked and blank runs collapsed."""
    out, section, masked = [], "", False
    for line in text.splitlines():
        if line.startswith("## "):
            section = line
        elif section == "## Problem / Intent" and line:
            if line.startswith("Draft:"):
                continue
            if not masked:
                line, masked = "<why>", True
        if line or (out and out[-1]):
            out.append(line)
    assert masked, "no Why paragraph under Problem / Intent"
    return out


def test_template_matches_the_generated_brief(tmp_path, capsys):
    brief = _generate(tmp_path, capsys)
    template = TEMPLATE.read_text(encoding="utf-8")
    assert _headings(template) == _headings(brief)
    assert len(_copy_rule(brief)) == 7
    assert _copy_rule(template) == _copy_rule(brief)


def test_example_brief_is_script_output(tmp_path, capsys):
    brief = _generate(tmp_path, capsys)
    example = EXAMPLE_BRIEF.read_text(encoding="utf-8")
    assert not any(line.startswith("Draft:") for line in example.splitlines())
    assert _without_why(example) == _without_why(brief)


def test_skill_text_for_the_brief_target():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    frontmatter, body = text.split("---\n", 2)[1:]
    hint = [line for line in frontmatter.splitlines() if line.strip().startswith("argument-hint:")]
    assert len(hint) == 1 and "interlock-brief" in hint[0]
    assert "(OpenSpec only)" not in text
    for needle in ("--target interlock-brief", "assets/interlock/explore-brief.md",
                   "references/interlock-brief-format.md", "/interlock:spec --brief", "invalid choice",
                   "cannot write"):
        assert needle in body, needle
    assert "A `.claude/` folder alone is not a signal." in " ".join(body.split())

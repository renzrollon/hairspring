"""Tests for skills/elicitation/artifact-mining/scripts/check_candidates.py."""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[2] / "skills" / "elicitation" / "artifact-mining"
SCRIPT = SKILL / "scripts" / "check_candidates.py"
HEADER = "ID,Statement,Type,Technique,Source,Location,Quote,Disposition,Reason,Owner,Kano,Requirement\n"


def _load():
    spec = importlib.util.spec_from_file_location("check_candidates", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cc = _load()


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    (tmp_path / "legacy").mkdir()
    (tmp_path / "legacy" / "post.sql").write_text(
        "-- header\n"
        "v_points := FLOOR(r.amount_cents / 100);    -- 1 point per SGD 1, rounded down\n"
        "IF v_points > 5000 THEN\n"
        "  v_points := 5000;  -- cap\n"
        "END IF;\n",
        encoding="utf-8",
    )
    (tmp_path / "support.csv").write_text(
        "id,body\n1,Hi I am Tan Wei Ling and my points from Tampines are missing\n", encoding="utf-8"
    )
    (tmp_path / "requirements").mkdir()
    return tmp_path


def _write(repo: Path, rows: str, header: str = HEADER) -> Path:
    path = repo / "requirements" / "candidates.csv"
    path.write_text(header + rows, encoding="utf-8")
    return path


def test_header_matches_asset():
    asset = (SKILL / "assets" / "candidates.csv").read_text(encoding="utf-8")
    assert asset == HEADER
    assert ",".join(cc.COLUMNS) + "\n" == HEADER


def test_example_is_valid():
    code = cc.main([str(SKILL / "examples" / "expected-output.csv"), "--root", str(SKILL / "examples" / "input")])
    assert code == 0


@pytest.mark.parametrize(
    "skill, target, expected",
    [
        ("interview-guide", "interview-support-lead.md", "interview-expected.csv"),
        ("elicitation-workshop", "workshop-redemption-delighters.md", "workshop-expected.csv"),
        ("observation-protocol", "observation-tampines-evening-checkout.md", "observation-expected.csv"),
    ],
)
def test_evidence_examples_mine_to_valid_candidates(tmp_path: Path, skill: str, target: str, expected: str, capsys):
    """Each evidence example, mined into its expected candidates, verifies and holds no personal data.

    Pins the skill-helper-scripts requirement on uncited capture rows and evidence scanning, and the
    candidate-register requirement that evidence files are mined as interview, workshop or observation.
    """
    examples = SKILL.parent / skill / "examples"
    elicitation = tmp_path / "requirements" / "elicitation"
    elicitation.mkdir(parents=True)
    (elicitation / target).write_text((examples / "expected-output.md").read_text(encoding="utf-8"), encoding="utf-8")
    code = cc.main([str(SKILL / "examples" / "evidence" / expected), "--root", str(tmp_path),
                    "--evidence", f"requirements/elicitation/{target}", "--format", "json"])
    report = json.loads(capsys.readouterr().out)
    assert code == 0
    assert "unmasked-personal-data" not in {f["rule"] for f in report["findings"]}


def test_valid_row_with_whitespace_and_gap(repo: Path):
    _write(repo, 'CAN-001,Earning is capped at 5000 points.,F,system-archaeology,S-04,legacy/post.sql:3-4,'
                 '"IF v_points > 5000 THEN ... v_points := 5000;",confirm,Legacy-only rule.,Mei Tan (SH-01),,\n')
    assert cc.main(["--root", str(repo)]) == 0


def test_fabricated_quote_is_an_error(repo: Path, capsys):
    _write(repo, 'CAN-001,Points are rounded up.,F,system-archaeology,S-04,legacy/post.sql:2,'
                 'CEIL(r.amount_cents / 100),keep,Backed by S-01 4.1.,,,\n')
    assert cc.main(["--root", str(repo)]) == 1
    assert "quote-not-found" in capsys.readouterr().out


def test_quote_outside_window_is_an_error(repo: Path):
    _write(repo, 'CAN-001,Earning is capped.,F,system-archaeology,S-04,legacy/post.sql:5,'
                 'FLOOR(r.amount_cents / 100),confirm,Legacy-only.,Mei Tan (SH-01),,\n')
    assert cc.main(["--root", str(repo), "--window", "1"]) == 1
    assert cc.main(["--root", str(repo), "--window", "3"]) == 0


def test_masked_personal_data_matches(repo: Path):
    _write(repo, 'CAN-001,Members see missing points.,F,feedback-analysis,S-03,support.csv:2,'
                 '"Hi I am [name] and my points from Tampines are missing",confirm,1 of 1 tickets.,PO,dissatisfier,\n')
    assert cc.main(["--root", str(repo)]) == 0


def test_structural_errors(repo: Path, capsys):
    _write(repo,
           'CAN-001,A.,F,system-archaeology,S-04,legacy/post.sql:2,FLOOR,confirm,Legacy-only.,,,\n'
           'CAN-001,B.,X,guessing,S-04,legacy/post.sql:2,FLOOR,maybe,,,,REQ12\n'
           'CAN-2,C.,F,system-archaeology,S-04,legacy/missing.sql:1,FLOOR,drop,Gone.,,,\n')
    assert cc.main(["--root", str(repo), "--format", "json"]) == 1
    report = json.loads(capsys.readouterr().out)
    rules = {f["rule"] for f in report["findings"]}
    assert {"missing-owner", "duplicate-id", "invalid-enum", "missing-field",
            "invalid-requirement-ref", "invalid-id", "location-not-found"} <= rules


def test_wrong_header_is_an_error(repo: Path):
    _write(repo, "CAN-001,A\n", header="ID,Text\n")
    assert cc.main(["--root", str(repo)]) == 1


def test_external_source_location_is_info_only(repo: Path, capsys):
    _write(repo, 'CAN-001,Members get an expiry reminder.,F,feedback-analysis,S-03,S-03 ticket 48851,'
                 'nobody told me,confirm,4 of 18 tickets.,Mei Tan (SH-01),dissatisfier,\n')
    assert cc.main(["--root", str(repo)]) == 0
    assert "unverified-location" in capsys.readouterr().out


def test_schema_prefix_override(repo: Path):
    (repo / "requirements" / "schema.json").write_text(
        json.dumps({"ids": {"candidate": {"prefix": "CND-", "digits": 2}}}), encoding="utf-8")
    _write(repo, 'CND-01,A.,F,system-archaeology,S-04,legacy/post.sql:2,FLOOR,confirm,Legacy-only.,PO,,\n')
    assert cc.main(["--root", str(repo)]) == 0


def test_usage_errors(tmp_path: Path):
    assert cc.main([str(tmp_path / "nope.csv")]) == 2
    with pytest.raises(SystemExit) as exc:
        cc.main(["--help"])
    assert exc.value.code == 0


# --- row-label anchors, --evidence, uncited rows and the personal-data scan -------------------

EV = "requirements/elicitation/interview-support-lead.md"


def _evidence(repo: Path, body: str, name: str = "interview-support-lead.md") -> Path:
    folder = repo / "requirements" / "elicitation"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(body, encoding="utf-8")
    return path


def _table(rows: str, label: str = "C", columns: str = "| # | Statement |") -> str:
    sep = "|" + "---|" * (columns.count("|") - 1)
    return f"{columns}\n{sep}\n{rows}\n"


def _cand(n: int, loc: str, quote: str = "we need points straight away", reason: str = "Said so.") -> str:
    return (f'CAN-{n:03d},Points show at once.,F,interview,S-01,{loc},"{quote}",keep,{reason},,,\n')


def _run(repo: Path, capsys, *extra: str):
    code = cc.main(["--root", str(repo), "--format", "json", *extra])
    out = capsys.readouterr()
    return code, (json.loads(out.out) if out.out else None), out.err


def _rules(report, rule):
    return [f for f in report["findings"] if f["rule"] == rule]


def test_row_label_with_no_row(repo: Path, capsys):
    _evidence(repo, _table("| C1 | we need points straight away |"))
    _write(repo, _cand(1, EV + "#C9"))
    code, report, _ = _run(repo, capsys)
    assert code == 1
    assert len(_rules(report, "anchor-not-found")) == 1


def test_quote_in_another_row(repo: Path, capsys):
    _evidence(repo, _table("| C3 | something else |\n| C5 | we need points straight away |"))
    _write(repo, _cand(1, EV + "#C3"))
    code, report, _ = _run(repo, capsys)
    assert code == 1
    assert len(_rules(report, "quote-not-found")) == 1


def test_label_used_in_two_tables(repo: Path, capsys):
    body = (_table("| O2 | capture text |") + "\n"
            + _table("| O2 | we need points straight away |", columns="| Ep | Debrief |"))
    _evidence(repo, body)
    _write(repo, _cand(1, EV + "#O2"))
    code, report, _ = _run(repo, capsys)
    assert code == 0
    assert not _rules(report, "quote-not-found")


def test_heading_anchor_searches_whole_file(repo: Path, capsys):
    (repo / "docs").mkdir()
    (repo / "docs" / "terms.md").write_text("# Terms\nwe need points straight away\n", encoding="utf-8")
    _write(repo, _cand(1, "docs/terms.md#section-4"))
    code, report, _ = _run(repo, capsys)
    assert code == 0
    assert not _rules(report, "quote-not-found") and not _rules(report, "anchor-not-found")


@pytest.mark.parametrize("loc", ["legacy/post.sql#L12", "docs/brief.md#L12"])
def test_line_anchor(repo: Path, capsys, loc: str):
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs" / "brief.md").write_text("we need points straight away\n", encoding="utf-8")
    (repo / "legacy" / "post.sql").write_text("we need points straight away\n", encoding="utf-8")
    _write(repo, _cand(1, loc))
    code, report, _ = _run(repo, capsys)
    assert code == 0
    assert not _rules(report, "quote-not-found") and not _rules(report, "anchor-not-found")


def test_label_anchor_on_non_markdown_file(repo: Path, capsys):
    (repo / "survey").mkdir()
    (repo / "survey" / "answers.csv").write_text("id,body\n1,we need points straight away\n", encoding="utf-8")
    _write(repo, _cand(1, "survey/answers.csv#C6"))
    code, report, _ = _run(repo, capsys)
    assert code == 0
    assert not _rules(report, "anchor-not-found")


def test_missing_evidence_file(repo: Path, capsys):
    _write(repo, "")
    code = cc.main(["--root", str(repo), "--evidence", "requirements/elicitation/nope.md"])
    assert code == 2
    assert "not found" in capsys.readouterr().err


def test_evidence_file_outside_root(repo: Path, tmp_path_factory, capsys):
    outside = tmp_path_factory.mktemp("outside") / "interview-x.md"
    outside.write_text("| C1 | x |\n", encoding="utf-8")
    _write(repo, "")
    code = cc.main(["--root", str(repo), "--evidence", str(outside)])
    assert code == 2
    assert "is outside --root" in capsys.readouterr().err


def test_evidence_finding_names_its_file(repo: Path, capsys):
    _evidence(repo, _table("| C1 | one |\n| C2 | two |"))
    _write(repo, _cand(1, EV + "#C1", quote="one"))
    code, report, _ = _run(repo, capsys, "--evidence", EV)
    assert code == 0
    finding = _rules(report, "uncited-capture-row")[0]
    assert finding["file"] == EV and finding["id"] == "C2"
    assert report["evidence"] == [{"file": EV, "capture_rows": 2, "labeled_rows": 2}]


def test_rows_checked_are_counted(repo: Path, capsys):
    rows = "\n".join(f"| C{i} | s{i} |" for i in range(1, 13))
    extra = _table("\n".join(f"| S{i} | s{i} |" for i in range(1, 9)), columns="| # | Summary |")
    _evidence(repo, _table(rows) + "\n" + extra)
    _write(repo, _cand(1, EV + "#C1", quote="s1"))
    assert cc.main(["--root", str(repo), "--evidence", EV]) == 0
    assert f"evidence {EV}: 12 capture rows, 20 labeled rows checked" in capsys.readouterr().out


def test_fact_row_with_no_candidate(repo: Path, capsys):
    _evidence(repo, _table("\n".join(f"| C{i} | s{i} |" for i in range(1, 5))))
    _write(repo, _cand(1, EV + "#C1", quote="s1") + _cand(2, EV + "#C2", quote="s2")
           + _cand(3, EV + "#C4", quote="s4"))
    code, report, _ = _run(repo, capsys, "--evidence", EV)
    assert code == 0
    assert [f["id"] for f in _rules(report, "uncited-capture-row")] == ["C3"]
    assert _rules(report, "uncited-capture-row")[0]["severity"] == "info"


def test_episodes_merged_into_one_candidate(repo: Path, capsys):
    _evidence(repo, _table("| O2 | s2 |\n| O5 | s5 |"))
    _write(repo, _cand(1, EV + "#O2", quote="s2", reason="Seen again also O5."))
    code, report, _ = _run(repo, capsys, "--evidence", EV)
    assert code == 0
    assert not _rules(report, "uncited-capture-row")


def test_label_in_two_tables_reported_once(repo: Path, capsys):
    body = (_table("| O1 | a |\n| O3 | b |") + "\n" + _table("| O3 | c |", columns="| Ep | Debrief |"))
    _evidence(repo, body)
    _write(repo, _cand(1, EV + "#O1", quote="a"))
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    assert [f["id"] for f in _rules(report, "uncited-capture-row")] == ["O3"]


def test_candidate_of_another_file(repo: Path, capsys):
    _evidence(repo, _table("| C1 | a |\n| C2 | b |"))
    _evidence(repo, _table("| C2 | b |"), name="interview-other.md")
    _write(repo, _cand(1, EV + "#C1", quote="a") + _cand(2, "requirements/elicitation/interview-other.md#C2", quote="b"))
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    assert [f["id"] for f in _rules(report, "uncited-capture-row")] == ["C2"]


def test_absolute_evidence_path(repo: Path, capsys):
    path = _evidence(repo, _table("| C1 | a |"))
    _write(repo, _cand(1, EV + "#C1", quote="a"))
    code, report, _ = _run(repo, capsys, "--evidence", str(path))
    assert code == 0
    assert not _rules(report, "uncited-capture-row") and not _rules(report, "unmined-evidence-file")
    assert report["evidence"][0]["file"] == EV


def test_folder_of_evidence_files(repo: Path, capsys):
    _evidence(repo, _table("| C1 | a |"))
    _evidence(repo, _table("| W1 | a |"), name="workshop-x.md")
    _evidence(repo, _table("| C1 | a |"), name="notes.md")
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", "requirements/elicitation/")
    assert [e["file"] for e in report["evidence"]] == [
        "requirements/elicitation/interview-support-lead.md", "requirements/elicitation/workshop-x.md"]


def test_file_never_mined(repo: Path, capsys):
    _evidence(repo, _table("\n".join(f"| W{i} | s |" for i in range(1, 7))), name="workshop-x.md")
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", "requirements/elicitation/workshop-x.md")
    unmined = _rules(report, "unmined-evidence-file")
    assert len(unmined) == 1 and unmined[0]["line"] == 1 and unmined[0]["id"] == ""
    assert not _rules(report, "uncited-capture-row")


def test_planned_session_has_no_capture_rows(repo: Path, capsys):
    _evidence(repo, _table("", columns="| # | Statement |").replace("\n\n", "\n"))
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    found = _rules(report, "no-capture-rows")
    assert len(found) == 1 and found[0]["line"] == 1 and found[0]["id"] == ""


def test_template_row_is_not_counted(repo: Path, capsys):
    _evidence(repo, _table("| C1 | {statement} | |", columns="| # | Statement | Note |"))
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    assert len(_rules(report, "no-capture-rows")) == 1
    assert not _rules(report, "unmined-evidence-file")
    assert report["evidence"][0]["labeled_rows"] == 0


def _scan(repo: Path, capsys, cell: str, label: str = "C6", columns: str = "| # | Statement |"):
    _evidence(repo, _table(f"| {label} | {cell} |", columns=columns))
    _write(repo, "")
    code, report, _ = _run(repo, capsys, "--evidence", EV)
    return code, _rules(report, "unmasked-personal-data")


def test_phone_number_in_capture_row(repo: Path, capsys):
    code, found = _scan(repo, capsys, "called from 9123 4567")
    assert code == 0 and len(found) == 1
    f = found[0]
    assert f["severity"] == "warning" and f["id"] == "C6"
    assert "digits" in f["message"] and "Statement" in f["message"]
    assert "9123" not in f["message"] and "4567" not in f["message"]


def test_masked_row_is_clean(repo: Path, capsys):
    assert _scan(repo, capsys, "[name] called from [phone]")[1] == []


def test_email_in_record_row(repo: Path, capsys):
    _, found = _scan(repo, capsys, "write to lim@example.com", label="T12", columns="| # | Said |")
    assert len(found) == 1 and found[0]["id"] == "T12" and "email" in found[0]["message"]
    assert "lim@example.com" not in found[0]["message"]


def test_nric_kind(repo: Path, capsys):
    _, found = _scan(repo, capsys, "id S1234567D given")
    assert len(found) == 1 and "nric" in found[0]["message"]
    assert "1234567" not in found[0]["message"]


def test_scan_skips_unlabeled_tables_prose_and_mermaid(repo: Path, capsys):
    _evidence(repo, "| Name | Email |\n|---|---|\n| Lim | lim@example.com |\n\n"
                    "Call 9123 4567 for details\n\n```mermaid\nflowchart TD\n| C1 | 91234567 |\n```\n")
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    assert not _rules(report, "unmasked-personal-data")


def test_scan_skips_template_row(repo: Path, capsys):
    _evidence(repo, _table("| C1 | {call 91234567} | |", columns="| # | Statement | Note |"))
    _write(repo, "")
    _, report, _ = _run(repo, capsys, "--evidence", EV)
    assert not _rules(report, "unmasked-personal-data")


@pytest.mark.parametrize("cell", [
    "on 2026-11-04", "since 2024-2025 ", "open 0800-2200", "about 10 000 000 points outstanding",
    "since 2024-2025 and open 0800-2200",
])
def test_scan_skips_dates_ranges_grouped_numbers(repo: Path, capsys, cell: str):
    assert _scan(repo, capsys, cell)[1] == []


@pytest.mark.parametrize("cell", ["call back on 9123-4567", "call 1 415 555 0123", "call 91234567"])
def test_digit_runs_shaped_like_a_range_are_reported(repo: Path, capsys, cell: str):
    found = _scan(repo, capsys, cell)[1]
    assert len(found) == 1 and "digits" in found[0]["message"]
    assert not any(ch.isdigit() for ch in found[0]["message"])


def test_text_output_names_evidence_file(repo: Path, capsys):
    _evidence(repo, _table("| C1 | one |"))
    _write(repo, "")
    cc.main(["--root", str(repo), "--evidence", EV])
    assert f"{EV}:1: info [unmined-evidence-file]" in capsys.readouterr().out


def test_register_finding_carries_file_in_json(repo: Path, capsys):
    _write(repo, _cand(1, "legacy/missing.sql:1"))
    _, report, _ = _run(repo, capsys)
    assert report["findings"][0]["file"].endswith("candidates.csv")


# --- Single writer, one mask list, hand-off metadata (task 3.8) ---

SKILLS = SKILL.parents[1]
TECHNIQUES = ("interview-guide", "elicitation-workshop", "observation-protocol")
EVIDENCE_FILES = SKILLS / "_primitives" / "re-templates" / "references" / "evidence-files.md"


def _frontmatter_field(skill_dir: Path, field: str) -> str:
    for line in (skill_dir / "SKILL.md").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(f"{field}:"):
            return line.split(":", 1)[1].strip().strip('"')
    raise AssertionError(f"{skill_dir.name}: no {field} in frontmatter")


def _names(value: str) -> set[str]:
    return {part.strip() for part in value.split(",") if part.strip()}


def test_candidates_header_asset_only_in_artifact_mining_and_re_templates():
    """Pins candidate-register: artifact-mining is the single writer, so only it and re-templates hold the header."""
    copies = sorted(SKILLS.rglob("assets/candidates.csv"))
    owners = {p.parents[1].name for p in copies}
    assert owners == {"artifact-mining", "re-templates"}
    contents = {p.read_text(encoding="utf-8") for p in copies}
    assert len(contents) == 1


def test_mask_tokens_line_equals_verifier_tokens():
    """Pins elicitation-evidence: one mask token list, held equal to the verifier's MASK."""
    lines = EVIDENCE_FILES.read_text(encoding="utf-8").splitlines()
    start = lines.index("## Mask tokens")
    body = [line for line in lines[start + 1:] if line.strip()]
    tokens = re.findall(r"`([^`]+)`", body[0])
    inner = re.search(r"\(\?:([^)]*)\)", cc.MASK.pattern).group(1)
    assert sorted(tokens) == sorted(f"[{t}]" for t in inner.split("|"))
    assert len(tokens) == len(set(tokens)) == 9


def test_files_naming_a_mask_token_point_at_evidence_files():
    """Pins elicitation-evidence: no skill keeps its own mask list; each points at the one reference."""
    offenders = []
    for path in sorted(SKILLS.rglob("*.md")):
        if path == EVIDENCE_FILES or not (path.name == "SKILL.md" or path.parent.name == "references"):
            continue
        text = path.read_text(encoding="utf-8")
        if cc.MASK.search(text) and "evidence-files.md" not in text:
            offenders.append(str(path.relative_to(SKILLS)))
    assert offenders == []


def test_hand_off_metadata_matches_design_decision_7():
    """Pins candidate-register: technique skills end at their evidence file and hand it to artifact-mining."""
    elicitation = SKILL.parent
    for name in TECHNIQUES:
        skill_dir = elicitation / name
        outputs = _names(_frontmatter_field(skill_dir, "outputs-to"))
        assert "artifact-mining" in outputs, name
        assert not outputs & {"requirement-classifier", "requirement-phrasing"}, name
        work_product = _frontmatter_field(skill_dir, "work-product")
        assert work_product.startswith("requirements/elicitation/") and "," not in work_product, name
        assert "candidates.csv" not in work_product, name
        assert not (skill_dir / "examples" / "expected-candidates.csv").exists(), name
    assert set(TECHNIQUES) <= _names(_frontmatter_field(SKILL, "inputs-from"))
    classifier = SKILLS / "foundations" / "requirement-classifier"
    assert not set(TECHNIQUES) & _names(_frontmatter_field(classifier, "inputs-from"))

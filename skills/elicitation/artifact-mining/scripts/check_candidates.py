#!/usr/bin/env python3
"""Check a re-skills candidate register (requirements/candidates.csv).

Stdlib only, Python 3.9+. Single-skill helper of `artifact-mining`.

Checks the fixed column order, CAN-nnn IDs, required fields and allowed values, and, most
importantly, that every Quote really appears at the Location it cites, so no candidate
requirement rests on a quote that is not in the artifact.

Exit codes: 0 no errors (warnings may be printed), 1 errors found, 2 usage or parse error.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

COLUMNS = [
    "ID", "Statement", "Type", "Technique", "Source", "Location", "Quote",
    "Disposition", "Reason", "Owner", "Kano", "Requirement",
]
REQUIRED = ["ID", "Statement", "Type", "Technique", "Source", "Location", "Quote", "Disposition", "Reason"]
ENUMS = {
    "Type": ["F", "Q", "C", "TBD"],
    "Technique": [
        "document-analysis", "system-archaeology", "feedback-analysis",
        "interview", "workshop", "observation", "questionnaire",
    ],
    "Disposition": ["keep", "drop", "confirm"],
    "Kano": ["", "TBD", "dissatisfier", "satisfier", "delighter", "indifferent"],
}
DEFAULT_IDS = {"candidate": ("CAN-", 3), "requirement": ("R-", 3), "source": ("S-", 2)}
MAX_QUOTE = 300

# Personal data in quotes is replaced by one of these markers; they match any text.
MASK = re.compile(r"\[(?:redacted|name|member|email|phone|address|nric|card|id)\]", re.I)
GAP = re.compile(r"\.\.\.|…")
LINE_LOC = re.compile(r"^(?P<path>[^#\s][^#]*?):(?P<start>\d+)(?:-(?P<end>\d+))?$")
ANCHOR_LOC = re.compile(r"^(?P<path>[^#\s][^#]*?)#(?P<anchor>\S+)$")

LABEL = re.compile(r"^[A-Z]{1,3}\d+$")
ROW_ANCHOR = re.compile(r"^[CWOTN]\d+$")
CAPTURE_LABEL = re.compile(r"^[CWO]\d+$")
EVIDENCE_GLOBS = ("interview-*.md", "workshop-*.md", "observation-*.md")
CELL_SPLIT = re.compile(r"(?<!\\)\|")
SEPARATOR_CELL = re.compile(r"^:?-+:?$")
# Shapes removed, in this order, before the digit-run match (each only where no digit touches it).
BENIGN_DIGITS = [
    re.compile(r"(?<!\d)(?:19|20)\d\d-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?!\d)"),
    re.compile(r"(?<!\d)(?:19|20)\d\d-(?:19|20)\d\d(?!\d)"),
    re.compile(r"(?<!\d)(?:[01]\d|2[0-3])[0-5]\d-(?:[01]\d|2[0-3])[0-5]\d(?!\d)"),
    re.compile(r"(?<!\d)(?<!\d )\d{1,3}(?: \d{3})+(?! ?\d)"),
]
# A grouped number of exactly three 3-digit groups (912 345 678) is also a common phone shape,
# so it is never removed as benign; a round figure such as 100 000 000 is a false positive to name.
PHONE_GROUPS = re.compile(r"\d{3} \d{3} \d{3}")
PERSONAL = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("digits", re.compile(r"\d(?:[ -]?\d){7,}")),
    ("nric", re.compile(r"\b[STFGM]\d{7}[A-Z]\b")),
]


class Finding:
    def __init__(self, severity: str, rule: str, line: int, cid: str, message: str, file: str = ""):
        self.severity, self.rule, self.line, self.id, self.message = severity, rule, line, cid, message
        self.file = file

    def as_dict(self) -> Dict[str, object]:
        return {"severity": self.severity, "rule": self.rule, "file": self.file, "line": self.line,
                "id": self.id, "message": self.message}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="check_candidates.py",
        description=(
            "Check requirements/candidates.csv: column order, CAN-nnn IDs, required fields, "
            "allowed values, and that every Quote appears at its cited Location."
        ),
        epilog="Exit codes: 0 no errors, 1 errors found, 2 usage or parse error.",
    )
    parser.add_argument(
        "file", nargs="?", default=None,
        help="candidate register to check (default: <root>/requirements/candidates.csv)",
    )
    parser.add_argument(
        "--root", default=".",
        help="repository root that Location paths are relative to (default: current directory)",
    )
    parser.add_argument(
        "--window", type=int, default=2,
        help="lines of tolerance around a cited line or range when matching a quote (default: 2)",
    )
    parser.add_argument(
        "--schema", default=None,
        help="schema.json for ID prefixes and digits (default: <root>/requirements/schema.json if present)",
    )
    parser.add_argument(
        "--evidence", action="append", default=[], metavar="PATH",
        help=("evidence file, or folder of interview-*, workshop-* and observation-* files, to check "
              "for uncited capture rows and unmasked personal data (repeatable)"),
    )
    parser.add_argument(
        "--format", choices=["text", "json"], default="text",
        help="output format: text (default) or json",
    )
    return parser


def _load_ids(schema_path: Optional[Path]) -> Dict[str, Tuple[str, int]]:
    ids = dict(DEFAULT_IDS)
    if schema_path and schema_path.is_file():
        data = json.loads(schema_path.read_text(encoding="utf-8"))
        for kind in ids:
            spec = (data.get("ids") or {}).get(kind) or {}
            ids[kind] = (spec.get("prefix", ids[kind][0]), int(spec.get("digits", ids[kind][1])))
    return ids


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _segments(quote: str) -> List[str]:
    parts = GAP.split(MASK.sub("\u0000", quote))
    out: List[str] = []
    for part in parts:
        out.extend(_norm(p) for p in part.split("\u0000"))
    return [p for p in out if p]


def quote_in(quote: str, text: str) -> bool:
    """True if every segment of ``quote`` occurs in ``text`` in order (whitespace-insensitive)."""
    haystack = _norm(text)
    pos = 0
    segments = _segments(quote)
    if not segments:
        return False
    for seg in segments:
        found = haystack.find(seg, pos)
        if found < 0:
            return False
        pos = found + len(seg)
    return True


class TableRow:
    def __init__(self, line: int, cells: List[str], header: List[str], text: str):
        self.line, self.cells, self.header, self.text = line, cells, header, text
        self.label = re.sub(r"[ `*]", "", cells[0]) if cells else ""

    @property
    def labeled(self) -> bool:
        return bool(LABEL.match(self.label))

    @property
    def template(self) -> bool:
        rest = [c.strip() for c in self.cells[1:]]
        return all(not c or (c.startswith("{") and c.endswith("}")) for c in rest)


def _split_row(line: str) -> List[str]:
    body = line.strip()[1:]
    cells = CELL_SPLIT.split(body)
    if len(cells) > 1 and cells[-1].strip() == "":
        cells = cells[:-1]
    return [c.strip() for c in cells]


def parse_rows(text: str) -> List[TableRow]:
    """Table rows (not separators or headers) of a Markdown text, outside Mermaid blocks."""
    rows: List[TableRow] = []
    in_mermaid = False
    prev: Optional[List[str]] = None
    header: Optional[List[str]] = None
    for number, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if in_mermaid:
            if stripped.startswith("```"):
                in_mermaid = False
            continue
        if stripped.lower().startswith("```mermaid"):
            in_mermaid, prev, header = True, None, None
            continue
        if not stripped.startswith("|"):
            prev, header = None, None
            continue
        cells = _split_row(raw)
        if cells and all(SEPARATOR_CELL.match(c) for c in cells):
            header = prev or []
            prev = None
            continue
        if header is None:
            prev = cells
            continue
        rows.append(TableRow(number, cells, header, raw))
    return rows


def _check_location(row: Dict[str, str], root: Path, window: int, ids, line: int, cid: str,
                    findings: List[Finding]) -> None:
    loc = row.get("Location", "").strip()
    quote = row.get("Quote", "")
    if not loc:
        return
    src_prefix = re.escape(ids["source"][0])
    if re.match(rf"^{src_prefix}\d+\b", loc):
        findings.append(Finding("info", "unverified-location", line, cid,
                                f"external location {loc!r} not verified"))
        return
    if "\\" in loc:
        findings.append(Finding("error", "bad-location", line, cid,
                                f"use forward slashes in {loc!r}"))
        return
    m_line, m_anchor = LINE_LOC.match(loc), ANCHOR_LOC.match(loc)
    rel = m_line.group("path") if m_line else m_anchor.group("path") if m_anchor else loc
    path = root / rel
    if not path.is_file():
        findings.append(Finding("error", "location-not-found", line, cid, f"file not found: {rel}"))
        return
    if m_anchor and rel.endswith(".md") and ROW_ANCHOR.match(m_anchor.group("anchor")):
        label = m_anchor.group("anchor")
        try:
            rows = [r for r in parse_rows(path.read_text(encoding="utf-8", errors="replace"))
                    if r.label == label]
        except OSError as exc:
            findings.append(Finding("error", "location-not-found", line, cid, f"cannot read {path}: {exc}"))
            return
        if not rows:
            findings.append(Finding("error", "anchor-not-found", line, cid,
                                    f"no table row labeled {label} in {rel}"))
        elif not quote_in(quote, "\n".join(r.text for r in rows)):
            findings.append(Finding("error", "quote-not-found", line, cid,
                                    f"quote not found in row {label} of {path.name}"))
        return
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        findings.append(Finding("error", "location-not-found", line, cid, f"cannot read {path}: {exc}"))
        return
    if m_line:
        start = int(m_line.group("start"))
        end = int(m_line.group("end") or start)
        if start < 1 or end < start or start > len(lines):
            findings.append(Finding("error", "bad-location", line, cid,
                                    f"line range {start}-{end} outside {len(lines)} lines"))
            return
        lo, hi = max(1, start - window), min(len(lines), end + window)
        if not quote_in(quote, "\n".join(lines[lo - 1:hi])):
            findings.append(Finding("error", "quote-not-found", line, cid,
                                    f"quote not found in {m_line.group('path')} lines {lo}-{hi}"))
        return
    if not quote_in(quote, "\n".join(lines)):
        findings.append(Finding("error", "quote-not-found", line, cid,
                                f"quote not found anywhere in {path.name}"))
    elif not m_anchor:
        findings.append(Finding("warning", "no-line", line, cid,
                                "location has no line number; use path:line"))


def check(file: Path, root: Path, window: int, ids,
          cites: Optional[List[Tuple[str, str, str]]] = None) -> List[Finding]:
    text = file.read_text(encoding="utf-8")
    if text.startswith("﻿"):
        text = text[1:]
    reader = csv.reader(io.StringIO(text))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise ValueError(f"{file}: empty file")
    findings: List[Finding] = []
    if header[: len(COLUMNS)] != COLUMNS:
        findings.append(Finding("error", "header", 1, "",
                                "header must be: " + ",".join(COLUMNS)))
        return findings
    if len(header) > len(COLUMNS):
        findings.append(Finding("warning", "header", 1, "",
                                "extra columns after Requirement: " + ",".join(header[len(COLUMNS):])))
    cand = re.compile(rf"^{re.escape(ids['candidate'][0])}\d{{{ids['candidate'][1]},}}$")
    req = re.compile(rf"^{re.escape(ids['requirement'][0])}\d{{{ids['requirement'][1]},}}$")
    seen: Dict[str, int] = {}
    for record in reader:
        line = reader.line_num
        if not any(c.strip() for c in record):
            continue
        record += [""] * (len(header) - len(record))
        row = {h: record[i].strip() if i < len(record) else "" for i, h in enumerate(header)}
        row["Quote"] = record[header.index("Quote")]
        cid = row["ID"]
        if not cand.match(cid):
            findings.append(Finding("error", "invalid-id", line, cid, f"ID {cid!r} does not match {cand.pattern}"))
        elif cid in seen:
            findings.append(Finding("error", "duplicate-id", line, cid, f"{cid} already used on line {seen[cid]}"))
        else:
            seen[cid] = line
        for col in REQUIRED:
            if not row.get(col, "").strip():
                findings.append(Finding("error", "missing-field", line, cid, f"{col} is empty"))
        for col, allowed in ENUMS.items():
            value = row.get(col, "")
            if value and value not in allowed:
                findings.append(Finding("error", "invalid-enum", line, cid,
                                        f"{col}={value!r}; allowed: {', '.join(a for a in allowed if a)}"))
        if row.get("Disposition") == "confirm" and not row.get("Owner"):
            findings.append(Finding("error", "missing-owner", line, cid,
                                    "confirm needs an Owner (person, role, SH-nn, or TBD)"))
        for ref in row.get("Requirement", "").split():
            if not req.match(ref):
                findings.append(Finding("error", "invalid-requirement-ref", line, cid,
                                        f"Requirement {ref!r} is not a requirement ID"))
        if len(row["Quote"]) > MAX_QUOTE:
            findings.append(Finding("warning", "quote-too-long", line, cid,
                                    f"quote has {len(row['Quote'])} characters; quote the minimum"))
        if row["Quote"].strip():
            _check_location(row, root, window, ids, line, cid, findings)
        if cites is not None:
            m = LINE_LOC.match(row.get("Location", "")) or ANCHOR_LOC.match(row.get("Location", ""))
            if m:
                anchor = m.groupdict().get("anchor") or ""
                cites.append((_rel_posix(root, m.group("path")), anchor, row.get("Reason", "")))
    return findings


def _rel_posix(root: Path, path: str) -> str:
    """Root-relative POSIX form of ``path`` (relative to root or absolute); as given if outside."""
    full = Path(path) if os.path.isabs(path) else root / path
    try:
        return full.resolve().relative_to(root.resolve()).as_posix()
    except (ValueError, OSError):
        return Path(path).as_posix()


def resolve_evidence(root: Path, given: Sequence[str]) -> List[str]:
    """Root-relative POSIX paths of the evidence files named by ``--evidence``; ValueError on misuse."""
    out: List[str] = []
    base = root.resolve()
    for item in given:
        path = Path(item) if os.path.isabs(item) else root / item
        if not path.exists():
            raise ValueError(f"{item} not found")
        try:
            rel = path.resolve().relative_to(base)
        except ValueError:
            raise ValueError(f"{item} is outside --root")
        files = [rel.as_posix()]
        if path.is_dir():
            found = sorted({p.name for pat in EVIDENCE_GLOBS for p in path.glob(pat) if p.is_file()})
            files = [(rel / name).as_posix() for name in found]
        out.extend(f for f in files if f not in out)
    return out


def _word_in(label: str, text: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(label)}(?![A-Za-z0-9])", text) is not None


def _personal_kinds(text: str) -> List[str]:
    for pattern in BENIGN_DIGITS:
        text = pattern.sub(lambda m: m.group(0) if PHONE_GROUPS.fullmatch(m.group(0)) else "#", text)
    return [kind for kind, pattern in PERSONAL if pattern.search(text)]


def check_evidence(rel: str, root: Path, cites: Sequence[Tuple[str, str, str]],
                   findings: List[Finding]) -> Dict[str, object]:
    text = (root / rel).read_text(encoding="utf-8", errors="replace")
    rows = [r for r in parse_rows(text) if r.labeled and not r.template]
    capture = [r for r in rows if CAPTURE_LABEL.match(r.label)]
    mine = [(anchor, reason) for path, anchor, reason in cites if path == rel]
    labels: List[str] = []
    for r in capture:
        if r.label not in labels:
            labels.append(r.label)
    cited = {lab for lab in labels if any(a == lab or _word_in(lab, reason) for a, reason in mine)}
    if not labels:
        findings.append(Finding("info", "no-capture-rows", 1, "", "no capture rows in this file", rel))
    elif not cited:
        findings.append(Finding("info", "unmined-evidence-file", 1, "",
                                f"{len(labels)} capture label(s) and no candidate cites this file", rel))
    else:
        for lab in labels:
            if lab not in cited:
                first = next(r for r in capture if r.label == lab)
                findings.append(Finding("info", "uncited-capture-row", first.line, lab,
                                        f"no candidate cites capture row {lab}", rel))
    for r in rows:
        for i, cell in enumerate(r.cells[1:], 1):
            column = r.header[i].strip() if i < len(r.header) and r.header[i].strip() else f"column {i + 1}"
            for kind in _personal_kinds(cell):
                findings.append(Finding("warning", "unmasked-personal-data", r.line, r.label,
                                        f"possible {kind} in column {column!r}; replace it with a mask token",
                                        rel))
    return {"file": rel, "capture_rows": len(capture), "labeled_rows": len(rows)}


def run(args: argparse.Namespace) -> int:
    root = Path(args.root)
    file = Path(args.file) if args.file else root / "requirements" / "candidates.csv"
    schema = Path(args.schema) if args.schema else root / "requirements" / "schema.json"
    if args.window < 0:
        sys.stderr.write("error: --window must be 0 or more\n")
        return 2
    if not file.is_file():
        sys.stderr.write(f"error: {file} not found\n")
        return 2
    try:
        ids = _load_ids(schema)
        evidence_files = resolve_evidence(root, args.evidence)
        cites: List[Tuple[str, str, str]] = []
        findings = check(file, root, args.window, ids, cites)
        for f in findings:
            f.file = str(file)
        evidence: List[Dict[str, object]] = []
        if not any(f.rule == "header" and f.severity == "error" for f in findings):
            for rel in evidence_files:
                evidence.append(check_evidence(rel, root, cites, findings))
    except (ValueError, json.JSONDecodeError, csv.Error, UnicodeDecodeError, OSError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    errors = [f for f in findings if f.severity == "error"]
    if args.format == "json":
        print(json.dumps({"file": str(file), "errors": len(errors),
                          "findings": [f.as_dict() for f in findings],
                          "evidence": evidence}, indent=2))
    else:
        for f in findings:
            label = f" {f.id}" if f.id else ""
            print(f"{f.file}:{f.line}: {f.severity} [{f.rule}]{label}: {f.message}")
        for e in evidence:
            print(f"evidence {e['file']}: {e['capture_rows']} capture rows, {e['labeled_rows']} labeled rows checked")
        print(f"{len(errors)} error(s), {len(findings) - len(errors)} other finding(s)")
    return 1 if errors else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())

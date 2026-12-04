# Guide: `spec-assembler`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | user (started by a person) | P2 | `requirements/spec/spec.md`, optionally `requirements/spec/spec.docx` |

Skill definition: [`skills/specification/spec-assembler/SKILL.md`](../../skills/specification/spec-assembler/SKILL.md)

## What it does

It assembles the work products under `requirements/` into one specification document. You choose the structure: an ISO/IEC/IEEE 29148 SRS outline (clause titles only), a lightweight arc42-aligned requirements chapter, or a Volere-structured document from your own licensed template. It adds a table of contents, cross-references, the glossary, attribute views, a traceability appendix and open issues. Requirement text is copied verbatim from `requirements.csv`. Nothing is rewritten.

## When to use it

- Someone needs "an SRS", "a spec document for the vendor, RFP, procurement or audit", or "one document with all requirements".
- You need to export the requirements to Word.
- A formal review or a contract baseline needs a document.

Start it yourself with `/spec-assembler [29148 | arc42 | volere] [audience or purpose]` (Claude Code plugin: `/re-skills:spec-assembler`; Codex: `$spec-assembler`).

**Skip it** when the requirements themselves still need work. The document shows gaps as open issues. It does not fix them.

| Instead, when... | Use |
| --- | --- |
| You need to write or fix requirements | [`requirement-phrasing`](requirement-phrasing.md) or [`user-story-refiner`](user-story-refiner.md) |
| You want to review the quality of the set | [`requirements-review`](requirements-review.md) |
| You need to build or refresh trace links | [`traceability-matrix`](traceability-matrix.md) |
| You need to hand requirements to coding agents or a requirements tool | [`to-openspec`](to-openspec.md) or [`reqif-bridge`](reqif-bridge.md) |

## Why use it

- **One document for people outside the team.** Procurement, auditors and vendors read a document. Engineering keeps a register.
- **No drift.** Every in-scope requirement appears once, with text equal to `requirements.csv`. The document is regenerated, not edited by hand.
- **Gaps are visible.** Each missing work product becomes a line naming the skill that produces it, and each defect (a `TBD`, a duplicate, a contradiction) becomes an open issue with an owner.
- **A scope you choose.** The default excludes `withdrawn` and `rejected`. For a contract baseline the skill recommends `agreed` and later.
- **Checked.** `spec_tool.py check` verifies blocks, links and scope. Volere sections are used only from your own licensed list.

## How to use it

1. Run `/spec-assembler 29148 for the procurement review`.
2. The agent reads the workspace. `requirements.csv` is required. Every other missing input becomes a gap line, not a stop.
3. It asks one batch: structure (with a recommendation), purpose and readers, status scope, baseline name, and whether you need `.docx`.
4. It copies the outline template and fills every section from the matching work product. It never adds, merges, splits or rewords a requirement.
5. It links every requirement ID, adds the attribute views, traceability and open issues, and shows you the header table, contents and open issues.
6. After you confirm, it writes `spec.md` and runs `spec_tool.py check`. Errors are fixed in the assembly, never in `requirements.csv`.
7. If you asked for Word and `pandoc` is installed, it also writes `spec.docx`.

**Non-interactive runs:** the 29148 outline, the default scope, version `working copy` and purpose `TBD`. The Volere option is never used.

```mermaid
flowchart TD
  A["/spec-assembler"] --> B["Read requirements/ workspace"]
  B --> C["Question batch: structure, scope, readers"]
  C --> D["Copy outline template"]
  D --> E["Fill sections, copy text verbatim"]
  E --> F["Mark gaps, link IDs"]
  F --> G["Views, traceability, open issues"]
  G --> H["Write spec.md, run spec_tool.py check"]
  H --> I{"pandoc and Word<br/>requested?"}
  I -- "yes" --> J["Write spec.docx"]
  I -- "no" --> K["requirements-review, baseline"]
  J --> K
```

## Example (loyalty-points sample)

**Input.** `/spec-assembler 29148 for the procurement review`. Mei Tan (SH-01) answered the batch on 2026-11-03: 29148 SRS; readers are Finance (Grace Lim, SH-03) and the POS vendor TillPoint (SH-09), who price the integration work from it on 2026-11-10; everything except withdrawn and rejected; no baseline name; Word wanted. The workspace has 11 requirements (R-026 withdrawn), one stories file, quality requirements, constraints, context, glossary and sources. It has no stakeholders file, models, `verification.csv` or `trace/trace.csv`.

**Header of `spec.md`:**

| Field | Value |
| --- | --- |
| Structure | ISO/IEC/IEEE 29148:2018 SRS outline (clause titles only) |
| Version | working copy |
| Date | 2026-11-03 |
| Requirements included | 10 requirements (F 4, Q 3, C 3); 1 excluded (withdrawn) |
| Open issues | 11 |

**Where requirements landed (trimmed):**

| Section | Content |
| --- | --- |
| 3.2 Functions | R-040, R-042 (from the stories file, with acceptance criteria), R-023, R-025 |
| 3.4 Performance requirements | R-080, R-082 |
| 3.6 Design constraints | R-100, R-104, each with mandating party and review date |
| 3.7 Standards compliance | R-103 |
| 3.5 Logical database requirements | "No content in the workspace. Produced by `domain-model`" |

**Open issues (trimmed):**

| # | Issue | Owner |
| --- | --- | --- |
| 1 | D-01: Is the points-expiry batch job in or out of scope? | SH-01 |
| 4 | R-080 target is TBD (Q1) | SH-02 Arjun Pillai with SH-09 |
| 6 | No domain model | TBD |
| 11 | No trace matrix: decision, code and test links are missing | TBD |

Full example: [`skills/specification/spec-assembler/examples/`](../../skills/specification/spec-assembler/examples/)

## What comes next

- [`requirements-review`](requirements-review.md) on the assembled set before the document leaves the team, then [`baseline`](baseline.md) to freeze the requirement versions the document shows.
- Feeds back to the skill named in each gap line ([`system-context`](system-context.md), [`stakeholder-map`](stakeholder-map.md), [`glossary`](glossary.md), [`domain-model`](domain-model.md), [`testability-check`](testability-check.md), [`traceability-matrix`](traceability-matrix.md)), to [`clarifying-questions`](clarifying-questions.md) with the open issues, and to [`requirement-phrasing`](requirement-phrasing.md) for defects found while assembling.

# Guide: `quality-requirements`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | user (you start it with `/quality-requirements`) | P0 | `requirements/quality-requirements.md`, Type Q rows in `requirements/requirements.csv` |

Skill definition: [`skills/specification/quality-requirements/SKILL.md`](../../skills/specification/quality-requirements/SKILL.md)

## What it does

It walks the nine ISO/IEC 25010:2023 product quality characteristics as a checklist, tailored to the system type, and turns each concern into a quality requirement with a metric, a target, a condition and a measurement method. Every missing value stays `TBD` with an open question and an owner. It also tags the requirements that drive the architecture and sorts out concerns that are really functions, constraints or design decisions.

## When to use it

- At project kick-off, or before a design or architecture review.
- Someone asks "what are the non-functional requirements" or "how fast, available or secure must it be".
- Tickets say fast, scalable, secure, reliable, auditable or user-friendly.

**Skip it** when one sentence already has its target.

| Instead, when... | Use |
| --- | --- |
| One statement already has its target | [`requirement-phrasing`](requirement-phrasing.md) |
| The concern is a mandate: regulation, platform, deadline | [`constraints-register`](constraints-register.md) |
| You need to check existing ones are verifiable | [`testability-check`](testability-check.md) |
| You have functional behavior questions | [`clarifying-questions`](clarifying-questions.md) |

## Why use it

- **Quality requirements are under-collected.** Nobody writes "must survive the year-end peak" into a ticket until the peak arrives. The walkthrough covers all nine characteristics every run, each with a decision and a reason.
- **No guessed numbers.** A target comes from a named person or source. A baseline goes in *Condition*, never in *Target*.
- **Each requirement can be verified.** Metric, target, condition and measurement method are all filled, or `TBD` with an owner.
- **Architecture drivers are visible.** The ones that need a structural choice are tagged with a reason, so the architect sees them early.
- **Misfiled concerns are routed.** "Auditable" often means a function. "Use Kafka" is a design decision. They are reported, not written as quality requirements.

## How to use it

1. Run `/quality-requirements` with the system or part and your notes. Claude Code plugin: `/re-skills:quality-requirements`. Codex: `$quality-requirements`. Argument hint: `[system or part, notes file] [planguage]`. Add `planguage` for Gilb-style blocks.
2. The agent reads the workspace, picks the system type and the tailoring (`core`, `check`, `rare` per characteristic), and collects the concerns already stated, with sources.
3. It asks stakeholders in batches of at most 7 questions, core characteristics first. Where it needs a target, it recommends a reference (a baseline, a vendor limit, a policy), never a number.
4. It writes one requirement per concern and fills all nine rows of the *Walkthrough*. It tags architecture drivers and records reclassified concerns.
5. It shows the tables. After you confirm, it writes `quality-requirements.md` and appends Type Q rows (`draft`) to `requirements.csv`.
6. It runs `requirement-linter`. `open-tbd` findings are expected. It ends with the open questions, their owners and the next steps.

```mermaid
flowchart TD
  A["Notes and concerns"] --> B["System type and<br/>tailoring"]
  B --> C["Walk all nine<br/>characteristics"]
  C --> D["Metric, target, condition,<br/>method per concern"]
  D --> E{"Really a quality<br/>requirement?"}
  E -- "function" --> F["requirement-phrasing"]
  E -- "mandate" --> G["constraints-register"]
  E -- "yes" --> H["Type Q row,<br/>architecture driver tag"]
  H --> I["quality-requirements.md,<br/>lint"]
```

## Example (loyalty-points sample)

**Input.** `/quality-requirements loyalty-points service (REST API and event consumer)`, after the 2026-11-03 session with Mei Tan (SH-01), Arjun Pillai (SH-02), Lena Koh (SH-05) and Wei Jie Chua (SH-08). Nobody had numbers for response times, availability or recovery.

**Walkthrough (trimmed):**

| Characteristic | Tailoring | Decision | Requirements |
| --- | --- | --- | --- |
| Performance efficiency | core | relevant | R-080, R-081, R-082 |
| Reliability | core | relevant | R-083, R-084, R-085 |
| Security | core | relevant | R-086, R-087, R-088 |
| Safety | rare | not relevant: no hardware (SH-08) | none |

**Two requirements (trimmed):**

| Requirement | Metric | Target | Condition | Driver |
| --- | --- | --- | --- | --- |
| R-080 | Server-side voucher validation time, 95th percentile, ms | TBD | At the planned peak load of R-082 | yes |
| R-082 | Purchase events accepted per minute, sustained; lost events | TBD events per minute for TBD minutes; zero lost events | Year-end peak; baseline: 9,000 purchases per minute at last year's peak (SH-08) | yes |

**Row appended to `requirements.csv`:**

```csv
R-080,Q,"WHEN the POS sends a voucher validation request at the planned peak load, the loyalty service shall return the validation result within TBD ms for 95% of requests.",S-07 (SH-02 I-02),must,draft,"""Checkout must not get slower"" (SH-02); ... target is open question Q1."
```

**Reclassified:** the TillPoint interface v2.1 and "PCI is out of scope" went to `constraints-register`. "Auditable" became a function for `requirement-phrasing` plus the integrity requirement R-088. Open question Q1 asks Arjun Pillai (SH-02) with SH-09 what 95th-percentile validation time the till can absorb.

Full example: [`skills/specification/quality-requirements/examples/`](../../skills/specification/quality-requirements/examples/)

## What comes next

- [`constraints-register`](constraints-register.md) for the mandates found, [`requirement-linter`](requirement-linter.md) on the new rows, and [`testability-check`](testability-check.md) to confirm verification methods. Share the architecture drivers with the architect, then [`requirements-review`](requirements-review.md).
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with every `TBD`, [`requirement-phrasing`](requirement-phrasing.md) with concerns that turned out to be functions, [`conflict-detector`](conflict-detector.md) when two targets compete, and [`glossary`](glossary.md) with new terms.

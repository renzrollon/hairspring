# Guide: `requirements-review`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Validation | user (a person starts it with `/requirements-review`; Claude Code plugin: `/re-skills:requirements-review`; Codex: `$requirements-review`). Argument hint: `[file, R-IDs, or a git base ref such as origin/main for a diff review]` | P0 | `requirements/reviews/review-YYYY-MM-DD.md` |

Skill definition: [`skills/validation/requirements-review/SKILL.md`](../../skills/validation/requirements-review/SKILL.md)

## What it does

It reviews a requirement set, or only the rows a pull request changed, against the quality criteria for single requirements (adequate, necessary, unambiguous, complete, understandable, verifiable) and for the set (consistent, non-redundant, complete, modifiable, traceable, conformant). It runs the linter first, grades adequacy and understandability before anything else, then reads from three perspectives: user, architect and tester. It writes a review file with numbered findings (F-nn), each with criterion, severity (blocker, major, minor), location and proposed fix, plus a verdict. Fixes are applied only after the author accepts them.

## When to use it

- Someone asks to "review these requirements".
- A pull request touches `requirements/`.
- Before you agree a set, hold a design review, plan a sprint or cut a baseline.

**Skip it** when you only want the wording and attribute checks.

| Instead, when... | Use |
| --- | --- |
| You only want deterministic wording checks | [`requirement-linter`](requirement-linter.md) |
| Two stakeholders want different things | [`conflict-detector`](conflict-detector.md), then [`conflict-to-decision`](conflict-to-decision.md) |
| You need verification methods and acceptance criteria per row | [`testability-check`](testability-check.md) |
| The rows are user stories that need splitting | [`user-story-refiner`](user-story-refiner.md), then review |

## Why use it

- **Cheap defects first.** A script catches what a script can, so judgment time goes to the rest.
- **Wrong or unreadable rows are not polished.** A row with a blocker or major finding on adequacy or understandability gets `—` for its other criteria.
- **Three independent readings.** User, architect and tester each get only their brief and the rows, so the readings do not converge.
- **Severity-ordered.** The reply shows the verdict and the blocker and major findings, so one blocker is not buried under fifty minor ones.
- **Detection and correction are separate.** No requirement changes until the author accepts a finding, and every applied fix is logged with who accepted it.

## How to use it

1. Run `/requirements-review`. Pass nothing for the full set, R-IDs, a file, or a base ref for a diff review: `/requirements-review origin/main`.
2. The agent fixes the scope. In a diff review, scope is the added or changed rows. A deleted row is itself a finding, because rows are withdrawn, never deleted.
3. It runs the linter first (`re-lint check --format json`, with `--changed-only <base>` for a diff) and records the command, exit code and summary line in the review header.
4. It grades adequacy and understandability for every scoped row.
5. It runs the user, architect and tester readings, in parallel subagents where possible, then checks the set against the whole register.
6. It merges candidates into findings, orders them by severity and decides the verdict: `not ready` with any blocker, `ready after fixes` with any major, otherwise `ready`.
7. It writes `requirements/reviews/review-YYYY-MM-DD.md` with every Resolution `open`, shows the verdict and the blocker and major findings, and asks which you accept.
8. For each finding you accept, reject (with a reason) or defer. Accepted fixes are applied through `requirement-phrasing`, linted, and marked `fixed`. Then rerun `/requirements-review <base>` on the diff of the fixes.

**Non-interactive runs:** steps up to writing the review file only. Every requirement stays unchanged. Correction always waits for the author.

```mermaid
flowchart TD
  A["Scope: set, IDs or diff"] --> B["Lint first"]
  B --> C["Grade adequacy and<br/>understandability"]
  C --> D["User reading"]
  C --> E["Architect reading"]
  C --> F["Tester reading"]
  D --> G["Set-level checks"]
  E --> G
  F --> G
  G --> H["Merge, grade, verdict"]
  H --> I["Write review file"]
  I --> J{"Author accepts finding?"}
  J -- "yes" --> K["requirement-phrasing fixes it"]
  J -- "no or defer" --> L["Logged in Correction log"]
```

## Example (loyalty-points sample)

**Input.** `/requirements-review origin/main` on PR #57 "Voucher redemption", requested by Wei Jie Chua (SH-08) on 2026-11-03. The PR adds eight rows, R-040 to R-047. Lint: `re-lint: 2 errors, 0 warnings, 1 info in 11 rows (1 file)`.

**Verdict: not ready.** 1 blocker, 5 major, 1 minor. Selected findings:

| ID | Severity | Criterion | Location | Finding | Proposed fix |
| --- | --- | --- | --- | --- | --- |
| F-01 | blocker | consistent | R-045, R-040 | R-045 issues a voucher on any request; R-040 requires at least 500 posted points. | Withdraw R-045 and keep R-040 if SH-07 confirms the minimum applies (Q5). Otherwise register the conflict with `conflict-detector`. |
| F-02 | major | adequate | R-046 | Names a database technology with no platform mandate cited. | If mandated (Q6), record as a constraint (Type C); otherwise record in an ADR and withdraw R-046. |
| F-03 | major | verifiable | R-043 | Weak word "fast": no target, so no test can pass or fail. | WHEN the POS sends a voucher validation request, the loyalty service shall return the voucher status within TBD ms for TBD % of requests. (Q1) |
| F-05 | major | unambiguous | R-044 | "Recent" has several readings. | List the member's unused vouchers issued in the last TBD days. (Q4) |

Open questions each carry an owner, for example Q1 to SH-02 Arjun Pillai and Q5 to SH-07 Priya Raman. `requirements.csv` is unchanged, and the agent asks Wei Jie which findings he accepts.

Full example: [`skills/validation/requirements-review/examples/`](../../skills/validation/requirements-review/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) applies accepted fixes. [`testability-check`](testability-check.md) handles findings on `verifiable`. [`conflict-detector`](conflict-detector.md) takes consistency findings between stakeholders, then [`conflict-to-decision`](conflict-to-decision.md).
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with the open questions, [`glossary`](glossary.md) for undefined terms, and [`requirement-linter`](requirement-linter.md) when a judgment finding should become a rule.

# Guide: `constraints-register`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | model (the agent starts it when the task matches) | P1 | `requirements/constraints.csv`, Type C rows in `requirements/requirements.csv` |

Skill definition: [`skills/specification/constraints-register/SKILL.md`](../../skills/specification/constraints-register/SKILL.md)

## What it does

It applies a mandate test to each statement that restricts how the solution is built, run or delivered. A real constraint becomes a Type C requirement, plus a detail row with the mandator, mandate reference, expiry, review date, negotiability and consequence if violated. Anything without an outside mandator is reported as a design decision for an ADR, and nothing is written.

## When to use it

- A statement says the solution must use, run on, comply with, integrate through, stay in or be live by something.
- Someone cites a regulation, contract, license, policy, platform standard, vendor interface, deadline or budget.
- You hear "we have to use X", "legal says", "the platform team requires", "data must stay in".
- Another skill found a mandate.

**Skip it** for a quality target with no outside mandate, and for a technology choice the team made itself.

| Instead, when... | Use |
| --- | --- |
| It is a quality target such as latency | [`quality-requirements`](quality-requirements.md) |
| The team chose the technology itself | An ADR for the architect |
| A constraint contradicts another constraint or requirement | [`conflict-detector`](conflict-detector.md) |

## Why use it

- **Real constraints surface early.** A missed mandate shows up late and expensively.
- **Fake ones are caught.** "We must use Kafka" with nobody mandating it freezes a design decision before anyone discussed it. The skill reports it as an ADR candidate.
- **No mandator, no constraint.** Every row names who requires it outside the team, and where that is written.
- **Dates are tracked.** `Expires` and `Review by` let you flag a constraint as overdue or expired. Nothing is invented: unknown values stay `TBD` with one open question to the mandator.
- **Three tests, in order.** Does it restrict how, does someone outside mandate it, can the team not change it alone? The first "no" decides.

## How to use it

1. Hand over the statements: a PRD, a policy, a transcript, or a conversation. The skill starts when they match. You can also name it: "use the constraints-register skill" (Claude Code plugin: `/re-skills:constraints-register`).
2. The agent reads `requirements/`, including existing constraints (it updates rather than duplicates), sources and stakeholders.
3. It applies the mandate test to each statement and picks a category: technical, legal, organizational, cultural or environmental.
4. For a missing mandator it asks "Who requires this? What happens if we don't?". In non-interactive mode it writes no row and lists the open question.
5. It writes one `shall` sentence per constraint to `requirements.csv` (Type C, `draft`) and one detail row to `constraints.csv` with the same ID. It shows the rows first when there are more than three.
6. It runs `requirement-linter` on the new IDs and reports: constraints written, ADR candidates, rerouted statements, open questions, overdue reviews.

```mermaid
flowchart TD
  A["Statement with a mandate"] --> B{"Restricts how, not<br/>what or how well?"}
  B -- "no" --> R["Reroute: function or<br/>quality requirement"]
  B -- "yes" --> C{"Outside mandator<br/>named?"}
  C -- "no" --> D["ADR candidate,<br/>no row written"]
  C -- "yes" --> E{"Team cannot change<br/>it alone?"}
  E -- "no" --> D
  E -- "yes" --> F["Category, shall sentence"]
  F --> G["Type C row +<br/>constraints.csv row"]
  G --> H["Lint, report"]
```

## Example (loyalty-points sample)

**Input.** Nine statements handed over on 2026-11-03 from the `quality-requirements` walkthrough and from the platform team and Finance.

**Mandate test (trimmed):**

| # | Statement | Outside mandator | Outcome | Requirement |
| --- | --- | --- | --- | --- |
| 1 | TillPoint loyalty interface v2.1 | POS vendor TillPoint (SH-09) | constraint, technical | R-100 |
| 3 | Transaction data kept 7 years | Finance (SH-03) under DRP-2024 (S-05) | constraint, legal | R-102 |
| 6 | Legacy contract ends 2027-03-31 | Finance (SH-03), vendor contract | constraint, organizational | R-105 |
| 7 | Use Kafka between the POS and the service | none named | unconfirmed: design decision unless a mandator is named | none |
| 8 | Write the service in Go | none (the squad's own choice) | design decision | none |
| 9 | Voucher validation must not slow down checkout | n/a | quality requirement | covered by R-080 |

**Row written to `requirements.csv`:**

```csv
R-102,C,The loyalty service shall retain each points transaction record for 7 years.,S-05 (DRP-2024); SH-03 2026-11-02,must,draft,Finance needs transaction records for audit under the retention policy DRP-2024.
```

**Matching `constraints.csv` columns for R-102:** Category `legal`; Mandated by "Finance, Grace Lim (SH-03), under DRP-2024"; Negotiable `no`; If violated "Failed financial audit"; Expires and Review by `TBD`, with one open question to SH-03.

**Hand-off:** R-102 is passed to `conflict-detector` against the data-minimization concern of the data protection officer (SH-04).

Full example: [`skills/specification/constraints-register/examples/`](../../skills/specification/constraints-register/examples/)

## What comes next

- [`conflict-detector`](conflict-detector.md) when a constraint contradicts another one, [`requirement-linter`](requirement-linter.md) on the new rows, and [`traceability-matrix`](traceability-matrix.md) so constraints trace to their mandate sources.
- Report ADR candidates to the architect.
- Feeds back to [`source-inventory`](source-inventory.md) when a mandate document has no source ID, [`clarifying-questions`](clarifying-questions.md) with unknown mandators and dates, and [`change-impact`](change-impact.md) when a constraint changes or expires.

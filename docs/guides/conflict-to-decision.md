# Guide: `conflict-to-decision`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Negotiation | user (a person starts it with `/conflict-to-decision`; Claude Code plugin: `/re-skills:conflict-to-decision`; Codex: `$conflict-to-decision`). Argument hint: `[CF-ID, R-IDs or a short description of the disagreement]` | P1 | `requirements/decisions/RDR-nnn-<slug>.md`, updated rows in `requirements/requirements.csv` and `requirements/conflicts.md` |

Skill definition: [`skills/negotiation/conflict-to-decision/SKILL.md`](../../skills/negotiation/conflict-to-decision/SKILL.md)

## What it does

It runs a resolution session for one requirements conflict with a technique you agree on: agreement, compromise, voting, variants or overruling. It records the outcome as a Requirements Decision Record (RDR) with MADR-style headings, so it can sit next to your ADRs. After you confirm, it updates the affected requirements. The agent prepares, asks and records. It never votes, sets a weight, scores an option or picks the outcome.

## When to use it

- Stakeholders must choose between conflicting requirements: "12 or 18 months?".
- [`conflict-detector`](conflict-detector.md) registered a conflict (CF-nn) and it is time to resolve it.
- A decision was taken in a meeting and you want it recorded with its reasons.

**Skip it** when you are not sure there is a conflict, or when the conflict is of type relationship or structural. Those go to escalation, and this skill only records the escalation owner's decision afterward.

| Instead, when... | Use |
| --- | --- |
| You need to find conflicts in the set | [`conflict-detector`](conflict-detector.md) |
| The choice is a technology or architecture decision ("Kafka or SQS") | An ADR in your ADR folder |
| An agreed requirement in a baseline must change | [`change-impact`](change-impact.md) |
| You need to rank many backlog items | [`prioritization`](prioritization.md) |

## Why use it

- **A conflict is resolved when the people with authority have chosen.** Named decision-makers confirm with a date. A loud preference is not agreement.
- **Reasons stay readable.** The RDR cites decision drivers, not "best option".
- **Decision matrices stay honest.** Weights are agreed and recorded before any option is scored. If someone asks to change weights after seeing totals, the matrix is invalid and the skill says so.
- **The losing requirement does not get built by accident.** It is rejected or withdrawn in the same RDR.
- **Nothing changes without your yes.** Each requirement update is listed with `Applied: no` until you confirm it.

## How to use it

1. Run `/conflict-to-decision CF-01`. You can also pass R-IDs or a short description. The skill then registers the conflict through `conflict-detector` first.
2. The agent reads the workspace: schema, glossary, requirements, conflicts, stakeholders and earlier RDRs. If an accepted RDR covers the topic, the new one supersedes it.
3. It frames the session with you, one question at a time, each with a recommended answer: the decision question, the named decision-makers, the constraints with sources, and the deadline.
4. It lists facts and assumptions, then the options: each side's position, any variant or compromise, and "defer" if waiting is real. Missing option parameters stay `TBD`.
5. You agree the technique and aid with the decision-makers. For a decision matrix, criteria, weights and scale are recorded first, then scored. For voting, voters and the rule are fixed first.
6. You tell the agent the outcome. If nobody decided, the RDR stays `proposed`.
7. The agent drafts the RDR from `assets/rdr.md` and a "Requirement Updates" table (keep, rewrite, new, reject or withdraw per row). Status is `accepted` only when every named decision-maker has confirmed.
8. You choose which updates to apply: all, some or none. The agent applies them, marks the CF entry `resolved`, and lints the changed rows.

If a requirement is in a baseline, or the change authority is a change control board, nothing is applied. The agent suggests [`change-impact`](change-impact.md) with the RDR as input.

**Non-interactive runs:** the agent does not facilitate or decide. The RDR holds what the input states. With no named decision-maker's decision, Status is `proposed` and the outcome reads `Pending: decision by <role>`.

```mermaid
flowchart TD
  A["Conflict CF-nn or R-IDs"] --> B{"Type relationship<br/>or structural?"}
  B -- "yes" --> C["Escalation owner decides,<br/>record as overruling"]
  B -- "no" --> D["Frame: question, decision-makers,<br/>constraints, deadline"]
  D --> E["Facts, assumptions, options"]
  E --> F["Agree technique and aid"]
  F --> G["Decision-makers decide"]
  C --> H["Draft RDR and update table"]
  G --> H
  H --> I{"User confirms updates?"}
  I -- "yes" --> J["Apply to requirements.csv<br/>and conflicts.md"]
  I -- "no" --> K["RDR stays proposed"]
  J --> L["requirement-linter on changed rows"]
```

## Example (loyalty-points sample)

**Input.** `/conflict-to-decision CF-01`. R-060 (from the programme terms, S-01) expires points after 12 months. R-061 (Priya Raman, SH-07) wants 18 months. Both are `must`. In the session on 2026-11-05, Mei Tan (SH-01, product owner) is the decision-maker. Grace Lim (SH-03) and Priya are consulted. The expiry period is printed in the programme terms, which must be final before launch.

**Criteria agreed before scoring, and the matrix** (scale 1 to 5, 5 = best):

| Criterion | Weight | A: 12 months | B: 18 months | C: 12 months, 18 for Gold |
| --- | --- | --- | --- | --- |
| Points liability | 3 | 5 (15) | 2 (6) | 4 (12) |
| Member engagement | 2 | 2 (4) | 5 (10) | 4 (8) |
| Implementation effort | 1 | 5 (5) | 5 (5) | 2 (2) |
| **Weighted total** (max 30) | | **24** | **21** | **22** |

**Outcome in RDR-001** (technique: overruling, aid: decision matrix). Mei chose A: liability carries the highest weight, and C adds a tier rule to terms, app copy and Finance's liability report. Mei confirmed on 2026-11-05. Dissent: Priya, who asks for an expiry reminder. Open question: do occasional shoppers reach 500 points within 12 months? (owner SH-07)

**Requirement updates after confirmation:**

| Requirement | Change | Before | After |
| --- | --- | --- | --- |
| R-060 | keep | Status proposed; Links empty | Status agreed; Links `RDR-001 CF-01` |
| R-061 | reject | Status draft; Links empty | Status rejected; Links `RDR-001 CF-01` |

`conflicts.md` gets CF-01 `Status: resolved`, `Decision: RDR-001`. Lint on R-060 and R-061 reports 0 errors.

Full example: [`skills/negotiation/conflict-to-decision/examples/`](../../skills/negotiation/conflict-to-decision/examples/)

## What comes next

- [`testability-check`](testability-check.md) on rewritten or new requirements, then [`requirements-review`](requirements-review.md) on the changed rows.
- [`traceability-matrix`](traceability-matrix.md) picks up the RDR from `requirements/decisions/` as trace evidence.
- Feeds back to [`conflict-detector`](conflict-detector.md) when the session surfaces another conflict, [`change-impact`](change-impact.md) when baselined requirements are affected, and [`glossary`](glossary.md) when the decision defines or narrows a term.

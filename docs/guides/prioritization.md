# Guide: `prioritization`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Management | user (you start it with `/prioritization`; Claude Code plugin: `/re-skills:prioritization`; Codex: `$prioritization`). Argument hint: `[items: IDs, epic, file or list]` | P1 | `requirements/priorities.csv`, `requirements/priorities.md` |

Skill definition: [`skills/management/prioritization/SKILL.md`](../../skills/management/prioritization/SKILL.md)

## What it does

It runs a requirements prioritization in six steps: goals and constraints, criteria, stakeholders, items, technique, and the run. Ad hoc techniques (MoSCoW, Top-10, Kano) are filled in by hand. Analytical ones (Wiegers weighted benefit, penalty, cost and risk; WSJF) are computed by `re-lint prioritize`. It writes the matrix and a short record of who agreed what and when.

## When to use it

- A backlog, release scope or MVP cut needs a defensible order.
- You ask "what do we build first?", "rank these requirements", "MoSCoW this" or "run WSJF".
- Stakeholders argue about priority.

**Skip it** when you are ordering implementation tasks inside one story. That is sprint planning, not a requirements prioritization.

| Instead, when... | Use |
| --- | --- |
| Two requirements contradict each other in content | [`conflict-detector`](conflict-detector.md) |
| One change request needs sizing and a decision | [`change-impact`](change-impact.md) |
| A stakeholder just stated the priority of one new requirement | [`requirement-phrasing`](requirement-phrasing.md) |

## Why use it

- **Weights are agreed before anyone scores.** The value, who agreed it and the date go into the record first, so weights cannot be tuned to a wanted order.
- **A script does the arithmetic.** Scores, ranks and ties come from `re-lint prioritize`, not from the agent's head.
- **Ties are named.** Items inside the tie band are flagged "tie, do not over-interpret", and the result is read in bands, not decimals.
- **Disagreement is not averaged away.** Scores at opposite ends of the scale for one item are registered as a conflict, and the item stays out of the matrix until resolved.
- **The agent never sets `Priority` alone.** The `Priority` column in `requirements.csv` changes only for items the decision-maker confirms.

## How to use it

1. Run `/prioritization R-004 R-021 R-026 R-043 R-061 R-063 R-100`, or give an epic, file or list.
2. The agent asks, one question at a time, which decision the ranking serves and what is fixed: deadline, capacity, legal or contractual musts. Fixed musts are listed as excluded, not scored.
3. Agree the criteria, the scorers (SH-IDs from `stakeholders.md`) and one decision-maker. Business stakeholders score benefit and penalty; the delivery team scores cost and risk.
4. Choose the technique with the table in `references/techniques.md`. For Wiegers, the decision-maker agrees the four weights now, before any score.
5. Collect integer scores on the agreed scale and write `requirements/priorities.csv` with the weights in a first `Weights` row.
6. Compute:

   ```sh
   re-lint prioritize requirements/priorities.csv --method wiegers --weights benefit=2,penalty=1,cost=1,risk=0.5 --out requirements/priorities.csv
   ```

   For WSJF, use `--method wsjf` without weights.
7. The agent presents bands, names the ties, proposes a cut line against capacity, and records the decision in `priorities.md`. It updates `Priority` only after you confirm.

```mermaid
flowchart TD
  A["Items to rank"] --> B["Goal and constraints"]
  B --> C["Criteria, scorers, decision-maker"]
  C --> D["Technique"]
  D --> E["Agree weights"]
  E --> F["Collect scores"]
  F --> G{"Scores far apart?"}
  G -- "yes" --> H["conflict-detector,<br/>item held back"]
  G -- "no" --> I["re-lint prioritize"]
  I --> J["Bands, ties, cut line"]
  J --> K["Decision recorded"]
```

## Example (loyalty-points sample)

**Input.** `/prioritization R-004 R-021 R-026 R-043 R-061 R-063 R-100`. Goal from Mei Tan (SH-01): pick what goes into the January release. Capacity from Wei Jie Chua (SH-08): "about four of these in January". R-100 is a fixed must (retention policy S-05) and is not ranked. Technique: Wiegers. Weights agreed by Mei Tan on 2026-10-30, before scoring: benefit 2, penalty 1, cost 1, risk 0.5. Scores are relative, 1 to 9.

**Result (`priorities.csv`):**

| Rank | ID | Title | Benefit | Penalty | Cost | Risk | Score | Tie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R-063 | Second approver for large adjustments | 2 | 8 | 2 | 1 | 1.043 | |
| 2 | R-021 | Points history in the app | 6 | 4 | 3 | 2 | 0.856 | |
| 3 | R-026 | Push notification when points are posted | 4 | 2 | 2 | 2 | 0.697 | |
| 4 | R-061 | Expiry reminder before points expire | 3 | 6 | 3 | 2 | 0.642 | tie, do not over-interpret |
| 5 | R-043 | Redeem a voucher in the app | 9 | 7 | 6 | 5 | 0.622 | tie, do not over-interpret |
| 6 | R-004 | Bonus campaign multiplier | 7 | 2 | 5 | 4 | 0.484 | |

**Reading it.** The capacity of about four puts the cut line inside the R-061 / R-043 tie, so the 0.020 difference must not decide it. Proposed cut: R-063, R-021 and R-026 in, the fourth slot R-061 or R-043, R-004 out. The decision is pending with Mei Tan, and `Priority` in `requirements.csv` is not updated yet.

Full example: [`skills/management/prioritization/examples/`](../../skills/management/prioritization/examples/)

## What comes next

- [`conflict-detector`](conflict-detector.md) for each disputed item, then [`conflict-to-decision`](conflict-to-decision.md).
- [`issue-sync`](issue-sync.md) to carry the order into the tracker, and [`baseline`](baseline.md) once the release scope is agreed.
- Feeds back to [`stakeholder-map`](stakeholder-map.md) when a criterion has no scorer, to [`user-story-refiner`](user-story-refiner.md) when items sit at mixed levels, and to [`change-impact`](change-impact.md) when nobody can score the cost of an item whose scope still changes.

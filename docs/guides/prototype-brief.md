# Guide: `prototype-brief`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Validation | user (a person starts it with `/prototype-brief`; Claude Code plugin: `/re-skills:prototype-brief`; Codex: `$prototype-brief`). Argument hint: `[R-IDs or topic to validate; or 'record <slug>' after the sessions]` | P2 | `requirements/elicitation/prototype-<slug>.md` |

Skill definition: [`skills/validation/prototype-brief/SKILL.md`](../../skills/validation/prototype-brief/SKILL.md)

## What it does

It writes a brief for a prototype that validates named requirements before they are built. The brief holds hypotheses tied to R-IDs, the kind (throwaway or evolutionary) and fidelity (paper, mock-up, native), participants, tasks, measures with thresholds agreed in advance, and stop criteria. After the sessions you run it again in record mode. It scores the results against the thresholds and proposes requirement updates: validated, changed or dropped. It plans what to learn. It does not design or build the prototype.

## When to use it

- Stakeholders are unsure a requirement is right, and only people using something can settle it.
- A UI flow, a message or a risky integration needs user feedback before it is built.
- You ask: "should we prototype this?", "validate these requirements with users", "plan a usability test".

**Skip it** when nothing will be decided differently whatever the result. Agree the requirement directly instead.

| Instead, when... | Use |
| --- | --- |
| You want written requirements checked for defects | [`requirements-review`](requirements-review.md) |
| You need pass/fail criteria for software that will be built | [`testability-check`](testability-check.md) |
| You want new ideas, not validation of named requirements | [`elicitation-workshop`](elicitation-workshop.md) |

## Why use it

- **A prototype without a decision behind it is a demo.** The brief names who decides what, and by when.
- **Thresholds are fixed before the first session.** Results are scored only against them, so nobody moves the goalposts.
- **Cheapest fidelity that works.** A hypothesis the chosen fidelity cannot test moves out of the brief, with where it goes instead.
- **Evidence flows back.** Each requirement ends as validated, changed, dropped or inconclusive, with a proposed row update.
- **Participants stay anonymous.** Notes use codes (P1 to P6), no names.

## How to use it

**Plan mode (default)**

1. Run `/prototype-brief R-044 R-048 R-049 R-050 R-051`, or give a topic. The agent proposes matching rows and confirms them. A requirement that does not exist yet is drafted first with `requirement-phrasing`.
2. The agent asks what will be decided with the results, who decides (a named person) and by when. If nothing depends on the outcome, it stops.
3. It writes one hypothesis per uncertain requirement, with the signal for validated, changed and dropped. Thresholds come from the decision-maker, otherwise they are `TBD` with a question.
4. It picks kind and fidelity with a reason, and moves out hypotheses the fidelity cannot test.
5. It plans participants and tasks (at least one task per hypothesis, no hints), then measures and stop criteria (a time box, an early stop, an escalation trigger).
6. It saves the brief with Status `planned`. No requirement changes.

**Record mode** (after the sessions)

7. Run `/prototype-brief record <slug>` with your session notes. The agent scores each hypothesis against the thresholds written before the sessions.
8. It proposes one flow-back row per requirement with `Applied: no`. You confirm which to apply, and the agent then runs [`requirement-linter`](requirement-linter.md) on the changed IDs.

**Non-interactive runs:** plan mode writes every unknown as `TBD` with its question. Record mode writes results and proposed changes with `Applied: no` and changes no requirement.

```mermaid
flowchart TD
  A["R-IDs or topic"] --> B["Name the decision<br/>and the decision-maker"]
  B --> C["Hypotheses with signals"]
  C --> D["Kind and fidelity"]
  D --> E["Participants, tasks,<br/>measures, stop criteria"]
  E --> F["Brief saved, Status planned"]
  F --> G["Run the sessions"]
  G --> H["prototype-brief record slug"]
  H --> I["Score against agreed thresholds"]
  I --> J["Flow back: validated,<br/>changed, dropped"]
  J --> K["User confirms, apply, lint"]
```

## Example (loyalty-points sample)

**Input.** Mei Tan (SH-01) on 2026-11-04: "Before the app team builds voucher redemption, I want members to try it." Six app beta members, a clickable mock-up (throwaway), two weeks from 2026-11-10. Thresholds agreed before any session: validated when at least 5 of 6 succeed. R-051 is kept if at least 3 of 6 would use it, dropped if at most 1 of 6.

R-048 (scanning the voucher QR code at the till) is moved out: it needs a real phone and a TillPoint scanner, so it goes to a native spike with the POS vendor (SH-09).

**Results (record mode, 2026-11-14):**

| H | Requirement | Evidence | Outcome |
| --- | --- | --- | --- |
| H1 | R-049 | 2 of 6 completed T1 without help; P4: "Just give me 5, 10 or 20 dollars, like a gift card." | changed |
| H2 | R-044 | 5 of 6 opened the voucher from the home screen without help | validated |
| H3 | R-050 | 6 of 6 restated the "points missing" message correctly | validated |
| H4 | R-051 | 0 of 6 would send a voucher; P5: "If someone sends me a voucher I'd think it's a scam." | dropped |

**Proposed flow back** (all `Applied: no` until Mei confirms):

| Requirement | Outcome | Proposed change |
| --- | --- | --- |
| R-049 | changed | Rewrite through `requirement-phrasing` to fixed voucher values of SGD TBD; Version + 1 |
| R-044, R-050 | validated | Links + the brief path; Status unchanged |
| R-051 | dropped | Status draft to rejected; Links + the brief path |

P5's fraud concern goes to SH-05.

Full example: [`skills/validation/prototype-brief/examples/`](../../skills/validation/prototype-brief/examples/)

## What comes next

- [`testability-check`](testability-check.md) on changed requirements, then [`requirements-review`](requirements-review.md) on the changed rows.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) for changed and new rows, [`conflict-detector`](conflict-detector.md) when results split stakeholders, and [`clarifying-questions`](clarifying-questions.md) for the open questions.

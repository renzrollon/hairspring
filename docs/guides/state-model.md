# Guide: `state-model`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | model (the agent starts it when the task matches) | P1 | `requirements/models/state-<entity>.md`, appended `WHILE` rows in `requirements/requirements.csv` |

Skill definition: [`skills/specification/state-model/SKILL.md`](../../skills/specification/state-model/SKILL.md)

## What it does

It builds the state machine of one business entity as a Mermaid `stateDiagram-v2`: states, events, guards and actions. It fills a state x event matrix in which every cell is a transition, `ignored`, `impossible` or `TBD`, and runs a completeness check for unreachable states, dead ends and missing transitions. It then derives one EARS `WHILE` requirement per state-dependent behavior and appends them as drafts.

## When to use it

- An entity has a lifecycle or a status field: payment, voucher, points transaction, order, application.
- Requirements say "only while", "once it is posted" or "after it expires".
- You ask "what states can X be in?" or "what happens if Y arrives when X is already Z?".
- You are about to implement a status column or a workflow.

**Skip it** when no business entity has a lifecycle that changes behavior.

| Instead, when... | Use |
| --- | --- |
| Work passes between several roles or systems | [`process-flow`](process-flow.md) |
| You describe one actor's interaction with the system | [`use-case-spec`](use-case-spec.md) |
| You need the entity's attributes and relationships | [`domain-model`](domain-model.md) |

## Why use it

- **Status bugs live in the cells nobody thought about.** A return after redemption or a hold released after a reversal shows up as a blank cell in the matrix.
- **Every cell needs an answer.** `ignored` and `impossible` need a reason and a source. The agent never picks one without a source: it asks, or writes `TBD (Qn)`.
- **Deterministic check.** `check_states.py` reads the diagram and the matrix and reports mismatches. A state is never deleted only to silence a finding.
- **Requirements and tests fall out.** Each state-dependent behavior becomes a `WHILE` requirement. Each transition and matrix cell becomes a test case for [`testability-check`](testability-check.md).

## How to use it

1. Name the entity: "Model the states of a points transaction and tell me what we have missed." The skill starts on its own when the task matches. You can also ask for it by name: "use the state-model skill" (Claude Code plugin: `/re-skills:state-model`).
2. The agent reads the glossary, `requirements.csv` and the domain model, and updates an existing `state-<entity>.md` in place. One entity per file.
3. It lists states (business conditions, not technical flags) and events, and draws the transitions as `From --> To : event [guard] / action`.
4. It fills the matrix, runs `check_states.py` and records the result. Every remaining gap gets an open question.
5. It derives `WHILE` requirements, shows the diagram, matrix and new rows, and after you confirm writes the model file and appends the rows.
6. It lints the new rows.

**Non-interactive runs:** unknown cells are `TBD (Qn)` with an owner role. The file and rows are still written.

```mermaid
flowchart TD
  A["Entity with a lifecycle"] --> B["List states and events"]
  B --> C["Draw transitions with guards"]
  C --> D["Fill state x event matrix"]
  D --> E["Run check_states.py"]
  E --> F{"Gaps or<br/>unreachable states?"}
  F -- "yes" --> G["Ask owner or write TBD with question"]
  G --> D
  F -- "no" --> H["Derive WHILE requirements"]
  H --> I["Write state-entity.md and rows"]
  I --> J["requirement-linter, testability-check"]
```

## Example (loyalty-points sample)

**Input.** "Model the states of a points transaction and tell me what we have missed." Sources: programme terms S-01, R-001, R-002, R-025, and answers from Lena Koh (SH-05) and Mei Tan (SH-01), 2026-11-02.

**Diagram (trimmed):**

```mermaid
stateDiagram-v2
  [*] --> Pending : purchaseCompleted / create transaction
  Pending --> Posted : returnWindowElapsed / add points to redeemable balance
  Pending --> OnHold : fraudHoldPlaced / record hold
  OnHold --> Posted : fraudHoldReleased [return window elapsed]
  OnHold --> Pending : fraudHoldReleased [else] / clear hold
  Posted --> Reversed : returnReceived / deduct points
  Posted --> Redeemed : redemptionApplied / deduct points
  Posted --> Expired : expiryDateReached / deduct points
  Redeemed --> [*]
  Expired --> [*]
  Reversed --> [*]
```

**Matrix, one row and the two gaps (trimmed):**

| State / event | fraudHoldReleased | returnReceived |
| --- | --- | --- |
| Posted | impossible (a hold blocks posting, R-025) | → Reversed |
| Reversed | TBD (Q2) | impossible (POS blocks a second return, SH-01 2026-11-02) |
| Redeemed | impossible (a hold blocks posting, R-025) | TBD (Q1) |
| Expired | impossible (a hold blocks posting, R-025) | ignored (balance unchanged, SH-01 2026-11-02) |

**Check result:** `check_states.py` exits 1 with 2 `matrix-gap` findings, each with an open question. Q1: a return after the points were redeemed (SH-01, SH-03). Q2: a hold released on a returned purchase (SH-05).

**Derived rows (trimmed):**

| ID | Text |
| --- | --- |
| R-060 | WHILE a points transaction is Pending, the loyalty service shall exclude its points from the member's redeemable balance. |
| R-063 | WHILE a points transaction is Posted, WHEN the POS sends a return for its purchase, the loyalty service shall deduct the transaction's points from the member's redeemable balance. |

Q4 (expiry period 12 or 18 months) is routed to [`conflict-detector`](conflict-detector.md).

Full example: [`skills/specification/state-model/examples/`](../../skills/specification/state-model/examples/)

## What comes next

- [`requirement-linter`](requirement-linter.md) on the new rows, then [`testability-check`](testability-check.md). [`requirements-review`](requirements-review.md) checks the set.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with every `TBD` cell, [`glossary`](glossary.md) with new state and event names, [`domain-model`](domain-model.md) when a state needs an attribute, [`conflict-detector`](conflict-detector.md) when two sources disagree on a transition, and [`requirement-phrasing`](requirement-phrasing.md) for transitions no requirement covers.

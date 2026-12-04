# Guide: `use-case-spec`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | user (started by a person) | P1 | `requirements/models/uc-<name>.md`, appended rows in `requirements/requirements.csv` |

Skill definition: [`skills/specification/use-case-spec/SKILL.md`](../../skills/specification/use-case-spec/SKILL.md)

## What it does

It writes one use case in a fixed Cockburn-style form: primary actor, goal, scope, level, stakeholders and interests, preconditions, minimal and success guarantees, trigger, main success scenario, alternatives, exceptions, business rules and open issues. It draws a use case diagram and, for branching scenarios, an activity diagram. Every system step links to a requirement ID or gets a new draft requirement.

## When to use it

- A team needs the end-to-end interaction for one actor goal before splitting stories, writing tests or estimating.
- You ask "write the use case for redeem voucher", "what are the alternative flows?" or "main flow and exceptions for checkout".

Start it yourself with `/use-case-spec <actor goal>` (Claude Code plugin: `/re-skills:use-case-spec`; Codex: `$use-case-spec`). The argument hint is `[actor goal, e.g. 'redeem voucher']`.

**Skip it** when there is no single actor goal. A name like "Manage points" is not one goal: the agent lists the goals hidden in it and asks which to write first.

| Instead, when... | Use |
| --- | --- |
| Work crosses several roles or teams with no single actor goal | [`process-flow`](process-flow.md) |
| You need the states of one entity and what each event does in each | [`state-model`](state-model.md) |
| You need backlog items with acceptance criteria | [`user-story-refiner`](user-story-refiner.md) |
| The system boundary or the actors are unclear | [`system-context`](system-context.md) |

## Why use it

- **Order and branches, not just a list.** A requirement list does not say in which order actor and system interact, or what happens when a step goes differently.
- **Every extension ends explicitly.** Each one resumes at a step, or ends in success or failure. The minimal guarantee must hold on every failure.
- **No screen scripts.** Steps state intentions ("Member asks to redeem a number of points"), with no buttons, endpoints or tables.
- **Linked to the register.** System steps point at existing requirement IDs. New ones are drafted with a source.
- **Unknowns stay visible.** An unknown value or reaction is `TBD (Qn)` with an owner. Nothing is guessed.

## How to use it

1. Run `/use-case-spec redeem voucher`.
2. The agent reads `context.md`, `stakeholders.md`, the glossary and `requirements.csv`, and checks that the goal is one user goal, not a bundle.
3. It interviews you one question at a time, each with a recommended answer: primary actor, scope, end point, trigger, preconditions, stakeholders and the minimal guarantee. It asks only what the sources do not answer.
4. It writes the main success scenario (3 to 9 steps, no conditions), then walks every step for extensions, split into alternatives (goal still reached) and exceptions (goal abandoned).
5. It links or drafts requirements per system step and draws the diagrams. The activity diagram is drawn when there are more than 3 extensions, a loop, or more than one session or channel.
6. After you confirm, it writes `uc-<name>.md`, appends the rows and lints them.

**Non-interactive runs:** unknown fields are `TBD` with an open issue. A goal that fails the level test produces no file, only candidate goals.

```mermaid
flowchart TD
  A["/use-case-spec actor goal"] --> B["Read context, stakeholders, requirements"]
  B --> C{"One user goal?"}
  C -- "no" --> D["List candidate goals, ask which first"]
  C -- "yes" --> E["Interview: actor, scope, end point, trigger"]
  E --> F["Main success scenario, 3 to 9 steps"]
  F --> G["Extensions: alternatives and exceptions"]
  G --> H["Link or draft requirement per system step"]
  H --> I["Use case diagram, activity diagram if needed"]
  I --> J["Write uc-name.md, append rows, lint"]
```

## Example (loyalty-points sample)

**Input.** `/use-case-spec redeem voucher`. Sources: interview I-01 with Mei Tan (SH-01), 2026-10-27, programme terms S-01, `context.md`. Answers from Mei Tan on 2026-11-03: the use case ends "on the bill", and the primary actor is the member.

**Frame:** primary actor Member (customer mobile app); supporting actors Cashier (TillPoint POS) and the fraud engine; scope loyalty-points service; level user goal.

**Main success scenario (trimmed):**

| Step | Actor | Action | Requirements |
| --- | --- | --- | --- |
| 1 | Member | Asks to redeem a number of points. | none: actor step |
| 2 | Loyalty service | Checks that the amount is at least the minimum (BR2) and within the member's redeemable balance (BR3). | R-040, new: R-043 |
| 3 | Loyalty service | Sends the redemption to the fraud engine for scoring. | new: R-044 |
| 5 | Loyalty service | Issues a single-use voucher worth SGD 1 per 100 points (BR1), deducts the points and returns the voucher code. | R-041, R-042, new: R-045, R-046 |
| 8 | Loyalty service | Validates the voucher for the POS, marks it Applied and returns its value. | new: R-047, R-048 |

**Extensions (trimmed):**

| Ref | Condition | Ending |
| --- | --- | --- |
| 2a | Requested points exceed the redeemable balance (alternative) | Member asks for a smaller amount; resume at step 2 |
| 4a | The fraud engine places a hold (exception) | Issue no voucher, balance unchanged (R-049); use case ends in failure |
| 4b | The fraud engine does not answer within TBD seconds (exception) | TBD (Q3); use case ends in failure |

**Diagram (copy of the sample):**

```mermaid
flowchart LR
  member["«actor»<br/>Member"]
  subgraph sud["Loyalty-points service"]
    uc1(["Redeem voucher"])
  end
  cashier["«actor»<br/>Cashier"]
  fraud["«system»<br/>Fraud engine"]
  member --- uc1
  uc1 --- cashier
  uc1 --- fraud
```

**Open issues (trimmed):** Q1 may a member redeem an amount that is not a multiple of 100 points (SH-01); Q3 how long to wait for the fraud engine (SH-05, SH-02); Q4 how long an unused voucher is valid (SH-01). Eight rows, R-043 to R-050, were appended as drafts.

Full example: [`skills/specification/use-case-spec/examples/`](../../skills/specification/use-case-spec/examples/)

## What comes next

- [`user-story-refiner`](user-story-refiner.md) to slice the scenario and its extensions into stories. [`testability-check`](testability-check.md) on the new rows: each path through the scenario is a test case. Then [`requirements-review`](requirements-review.md).
- [`state-model`](state-model.md) when an object in the use case has a lifecycle (here Voucher, Q6), and [`process-flow`](process-flow.md) when the scenario hides hand-overs between several roles.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with every `TBD`, [`glossary`](glossary.md) with new terms, and [`system-context`](system-context.md) when scope or actors are unclear.

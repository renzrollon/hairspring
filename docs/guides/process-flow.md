# Guide: `process-flow`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | model (the agent starts it when the task matches) | P1 | `requirements/models/flow-<name>.md` |

Skill definition: [`skills/specification/process-flow/SKILL.md`](../../skills/specification/process-flow/SKILL.md)

## What it does

It draws a business process as an activity diagram with swimlanes: a Mermaid flowchart with one lane per responsible role or system. Decisions have labeled outcomes, and parallel steps sit between a fork and a join. Long exception paths become separate flows by a fixed readability rule. Tables list lanes, steps and decisions, and link each step to requirement IDs.

## When to use it

- Work passes between people, teams or systems: refunds, returns, approvals, onboarding, month-end.
- Someone asks "who does what", "draw the process", "what happens after X" or "where can this go wrong".
- A ticket or use case hides hand-overs between roles.

**Skip it** for one actor pursuing one goal with the system, and for the lifecycle of one entity.

| Instead, when... | Use |
| --- | --- |
| One actor pursues one goal with the system | [`use-case-spec`](use-case-spec.md) |
| You need states and events of one entity | [`state-model`](state-model.md) |
| You need the system boundary and interfaces | [`system-context`](system-context.md) |
| You need the business objects and relationships | [`domain-model`](domain-model.md) |

## Why use it

- **Defects sit at hand-overs.** A step nobody owns, a decision with a missing outcome, a refund waiting for a system it should not wait for. Lanes make each one visible.
- **No invented owners.** A step whose owner nobody named goes in a lane `Unassigned (TBD)` with an open question.
- **Readable by rule.** The main flow has at most 15 action and decision nodes and at most 3 decisions. Longer exception paths get their own diagram.
- **Linked to requirements.** Each system step shows its R-IDs. A step with no requirement becomes a requirement candidate for `requirement-phrasing`. The skill does not write `requirements.csv`.
- **Paths become tests.** Each path from start to end is a test scenario.

## How to use it

1. Give the agent process material: interview notes, a runbook, a ticket, an observation record. Ask: "Draw the return process." The skill starts on its own when the task matches. You can also name it: "use the process-flow skill" (Claude Code plugin: `/re-skills:process-flow`).
2. The agent reads the workspace and fixes the frame: trigger, normal outcome and scope. Two different triggers mean two flows.
3. It names the lanes from `stakeholders.md` and `context.md`, then draws the main flow with verb-and-object labels and labeled decision edges.
4. It applies the readability rule and moves long exception paths into their own flows, shown in the main flow as one `[[Exception flow: name]]` node.
5. It links requirements, lists candidates and open questions, and checks that every node is reachable and every decision covers its cases.
6. It shows the diagrams and tables. After you confirm, it writes `models/flow-<name>.md`.

```mermaid
flowchart TD
  A["Process material"] --> B["Trigger, outcome, scope"]
  B --> C["Lanes from stakeholders<br/>and context"]
  C --> D["Main flow:<br/>max 15 nodes, 3 decisions"]
  D --> E{"Exception path<br/>longer than 2 nodes?"}
  E -- "yes" --> F["Own exception flow"]
  E -- "no" --> G["Keep inline"]
  F --> H["Link R-IDs,<br/>list candidates"]
  G --> H
  H --> I["Write flow-name.md"]
```

## Example (loyalty-points sample)

**Input.** "Draw the return process for purchases that earned points, from the till to the member's points." Sources: interview I-02 (Arjun Pillai, SH-02, 2026-10-30), Daniel Ng (SH-06, 2026-10-31), the points-transaction state model and R-062 to R-068.

**Main flow (trimmed copy):**

```mermaid
flowchart TB
  subgraph till["Cashier at POS"]
    t1("Process return at the till")
    f1{{fork}}
    t2("Refund payment to member")
    t3("Send return event to loyalty service")
  end
  subgraph svc["Loyalty-points service"]
    s1("Find original points transaction")
    d1{"Transaction found?"}
    d2{"Transaction state?"}
    s2("Reverse points without changing redeemable balance")
    s3("Deduct points from redeemable balance")
    x1[["Exception flow: unmatched return"]]
    j1{{join}}
  end
  t1 --> f1
  f1 --> t2 --> j1
  f1 --> t3 --> s1 --> d1
  d1 -->|yes| d2
  d1 -->|no| x1 --> j1
  d2 -->|"Pending, OnHold"| s2 --> j1
  d2 -->|Posted| s3 --> j1
```

**Decisions and readability:**

| Node | Question | Outcomes | Source |
| --- | --- | --- | --- |
| d2 | Transaction state? | Pending, OnHold; Posted; Expired; Redeemed | R-062, R-063, R-064, R-068; Redeemed is open (Q1) |

| Measure | Main flow | Unmatched return | Limit |
| --- | --- | --- | --- |
| Action and decision nodes | 11 | 10 | 15 |
| Decisions | 2 | 3 | 3 |

The unmatched-return path (support review, adjustment, second-agent approval above 5,000 points) is longer than 2 nodes, so it is its own flow. The fork shows the point from I-02: the refund does not wait for loyalty. Open question Q1 asks what happens when a purchase is returned after its points were redeemed (SH-01 Mei Tan, SH-03 Grace Lim).

Full example: [`skills/specification/process-flow/examples/`](../../skills/specification/process-flow/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) with the requirement candidates, and [`testability-check`](testability-check.md) (each path is a test scenario). Then [`requirements-review`](requirements-review.md) for the set.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with unassigned lanes and `TBD` branches, [`state-model`](state-model.md) when a decision is really "which state", [`stakeholder-map`](stakeholder-map.md) when a lane has no named representative, and [`glossary`](glossary.md) with new terms.

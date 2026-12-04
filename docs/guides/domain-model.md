# Guide: `domain-model`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | model (the agent starts it when the task matches) | P1 | `requirements/models/domain-model.md` |

Skill definition: [`skills/specification/domain-model/SKILL.md`](../../skills/specification/domain-model/SKILL.md)

## What it does

It draws the business objects of the system as a Mermaid `classDiagram` (or `erDiagram` on request): classes with business attributes, and associations with a verb-phrase label and a multiplicity at both ends. Each multiplicity comes from a requirement, a rule or the glossary, or is `TBD` with an open question. It then cross-checks the model against the glossary and lists the vocabulary findings for the `glossary` skill.

## When to use it

- Requirements or tickets mention several business objects and nobody has drawn how they relate.
- Someone asks for "the data model" or "an ER diagram".
- You suspect vocabulary defects: two words for one thing, or one word for two things.

**Skip it** for physical database design (keys, indexes, column types). That is a design activity, not requirements.

| Instead, when... | Use |
| --- | --- |
| You need the lifecycle of one entity | [`state-model`](state-model.md) |
| You need to write or merge glossary entries | [`glossary`](glossary.md) |
| You need steps and responsibilities across roles | [`process-flow`](process-flow.md) |

## Why use it

- **Hidden assumptions become visible.** "The member's voucher" and "the store of a purchase" imply objects and counts. The model states them, each with its source.
- **Unknown counts are marked.** `TBD` multiplicities become open questions, not guesses.
- **The glossary gets tested.** A class with no term, a term with no class, a synonym and a homonym are each recorded with evidence and a proposed action.
- **The glossary stays with its owner.** The skill never edits `glossary.md` or `requirements.csv`. It hands findings over.
- **Business level only.** No technical keys, foreign keys, audit columns, methods or classes like `MemberService`.

## How to use it

1. Ask: "Draw the domain model from our requirements and glossary." The skill starts on its own when objects are discussed. You can also name it: "use the domain-model skill" (Claude Code plugin: `/re-skills:domain-model`).
2. The agent reads `glossary.md`, `requirements.csv`, `context.md` and an existing model (updated in place). Without a glossary, every class becomes a finding.
3. It lists nouns and keeps only business objects as classes. Actors, rules and synonyms are not classes.
4. It draws the diagram and fills the Classes and Associations tables.
5. It runs `check_glossary.py` and reads the requirement text for synonyms and homonyms. Terms you decide are not business objects are recorded and ignored on rerun.
6. It shows the diagram and findings. After you confirm, it writes `models/domain-model.md`.

```mermaid
flowchart TD
  A["Requirements and glossary"] --> B["Collect nouns,<br/>keep business objects"]
  B --> C["Draw classDiagram,<br/>multiplicity with source"]
  C --> D["Classes and<br/>Associations tables"]
  D --> E["check_glossary.py<br/>plus reading the text"]
  E --> F["Findings to glossary,<br/>TBD to clarifying-questions"]
  F --> G["Write models/domain-model.md"]
```

## Example (loyalty-points sample)

**Input.** "Draw the domain model for the loyalty service from our requirements and glossary." Ten requirements (R-001 to R-066 excerpt) and eleven glossary terms. No `context.md`, no `schema.json`: the default schema is used, and the file says so.

**Diagram (trimmed):**

```mermaid
classDiagram
  direction LR
  class Member {
    pointsBalance: Points
    redeemableBalance: Points
  }
  class Purchase {
    amount: Money
  }
  class PointsTransaction {
    points: Points
    state: PointsTransactionState
  }
  class Voucher {
    voucherCode: Text
    value: Money
  }
  class Tier
  Member "1" --> "0..*" PointsTransaction : holds
  Purchase "1" --> "1" PointsTransaction : earns
  Member "1" --> "0..*" Voucher : redeems
  Voucher "TBD" --> "1..*" PointsTransaction : uses points of
  Member "0..*" --> "TBD" Tier : holds
```

**Glossary cross-check (trimmed):**

| # | Finding | Term or class | Proposed action |
| --- | --- | --- | --- |
| G1 | class-without-term | Store | Add the term Store |
| G2 | class-without-term | Tier | Add the term Tier; definition TBD (Q4) |
| G5 | synonym | customer, Member | Add "customer" as a synonym of Member, or reword R-020 and R-021 with "member" |
| G6 | homonym | balance | Define Redeemable balance as its own term |

**Open questions:** Q3 asks whether one transaction's points can be split across several vouchers (SH-01 Mei Tan, SH-03 Grace Lim). Q4 asks what a tier is and who assigns it (SH-01 Mei Tan).

Full example: [`skills/specification/domain-model/examples/`](../../skills/specification/domain-model/examples/)

## What comes next

- [`glossary`](glossary.md) with the cross-check findings. [`state-model`](state-model.md) for each class whose status drives behavior, such as `PointsTransaction`. Then [`requirements-review`](requirements-review.md) for the set.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) when a requirement uses a synonym, [`clarifying-questions`](clarifying-questions.md) with every `TBD` multiplicity, and [`system-context`](system-context.md) when a class lives outside the system boundary.

# Skill guides

One guide per skill: what it does, when to use it, why, how to run it, a diagram, and a worked example on the [loyalty-points sample](../../examples/loyalty-points/). The guides are for people. Agents read the skill's own `SKILL.md`, which stays the source of truth: if a guide and its `SKILL.md` disagree, the `SKILL.md` wins.

How to start a skill:

| Invocation | How it starts | Example |
| --- | --- | --- |
| **user** | You type `/name` (Claude Code plugin: `/re-skills:name`; Codex: `$name`) | `/system-context loyalty-points service` |
| **model** | The agent starts it when the conversation matches its description; you can also name it | "use the requirement-linter skill" |
| **primitive** | Other skills call it; you never start it yourself | `re-ids` allocates `R-030` |

New to the catalogue? Read [getting-started.md](../getting-started.md) first. It runs one feature through the MVP loop.

## The MVP loop

```mermaid
flowchart LR
  S["Scope<br/>system-context"] --> E["Elicit<br/>clarifying-questions<br/>artifact-mining"]
  E --> P["Specify<br/>requirement-phrasing<br/>user-story-refiner<br/>quality-requirements"]
  P --> V["Validate<br/>requirement-linter<br/>requirements-review<br/>testability-check"]
  V --> T["Trace<br/>traceability-matrix"]
  T --> C["Change<br/>change-impact"]
  C --> P
```

The full hand-off graph between all skills is in [pipeline.md](../pipeline.md).

## Guides by stage

| Stage | Skill | Invocation | Priority | Use it when you have... |
| --- | --- | --- | --- | --- |
| Foundations | [`re-setup`](re-setup.md) | user | P1 | A repo with no `requirements/` workspace yet |
| Foundations | [`glossary`](glossary.md) | model | P0 | Domain words that people use differently |
| Foundations | [`requirement-classifier`](requirement-classifier.md) | model | P1 | A PRD, transcript or chat full of requirement-like sentences |
| Scope and context | [`system-context`](system-context.md) | user | P0 | A new system or feature whose boundary is unclear |
| Scope and context | [`stakeholder-map`](stakeholder-map.md) | user | P1 | No clear list of who has a say |
| Scope and context | [`source-inventory`](source-inventory.md) | model | P1 | Documents, people and systems to elicit from, and no register of them |
| Elicitation | [`clarifying-questions`](clarifying-questions.md) | model | P0 | A vague ticket you are about to implement |
| Elicitation | [`artifact-mining`](artifact-mining.md) | model | P0 | Legacy code, runbooks, contracts, tickets or support logs |
| Elicitation | [`interview-guide`](interview-guide.md) | user | P1 | A stakeholder interview to prepare or write up |
| Elicitation | [`elicitation-workshop`](elicitation-workshop.md) | user | P2 | A group session to design and capture |
| Elicitation | [`questionnaire-builder`](questionnaire-builder.md) | user | P2 | Findings to confirm or quantify across many people |
| Elicitation | [`observation-protocol`](observation-protocol.md) | user | P2 | Work you need to watch being done |
| Specification | [`requirement-phrasing`](requirement-phrasing.md) | model | P0 | Statements to turn into one testable sentence each |
| Specification | [`user-story-refiner`](user-story-refiner.md) | user | P0 | A user story or epic for refinement |
| Specification | [`quality-requirements`](quality-requirements.md) | user | P0 | "It must be fast / secure / scalable" |
| Specification | [`use-case-spec`](use-case-spec.md) | user | P1 | An interaction that needs a full scenario with alternatives |
| Specification | [`domain-model`](domain-model.md) | model | P1 | Business objects and their relationships to pin down |
| Specification | [`process-flow`](process-flow.md) | model | P1 | A business process across several roles or systems |
| Specification | [`state-model`](state-model.md) | model | P1 | An entity whose behavior depends on its status |
| Specification | [`constraints-register`](constraints-register.md) | model | P1 | Mandated limits: legal, technical, organizational |
| Specification | [`spec-assembler`](spec-assembler.md) | user | P2 | A need for one specification document |
| Negotiation | [`conflict-detector`](conflict-detector.md) | model | P1 | A requirement set that may contradict itself |
| Negotiation | [`conflict-to-decision`](conflict-to-decision.md) | user | P1 | Two requirements that cannot both be true |
| Validation | [`requirement-linter`](requirement-linter.md) | model | P0 | A PR that changes `requirements/` |
| Validation | [`requirements-review`](requirements-review.md) | user | P0 | A requirement set to review before it is agreed |
| Validation | [`testability-check`](testability-check.md) | model | P0 | Requirements about to get tests |
| Validation | [`prototype-brief`](prototype-brief.md) | user | P2 | Requirements to validate with users before building |
| Management | [`traceability-matrix`](traceability-matrix.md) | model | P0 | An auditor asking "which tests cover R-044?" |
| Management | [`change-impact`](change-impact.md) | user | P0 | A change request |
| Management | [`prioritization`](prioritization.md) | user | P1 | A backlog to rank |
| Management | [`attribute-schema`](attribute-schema.md) | model | P2 | Attributes to define, or a view of the register for one audience |
| Management | [`baseline`](baseline.md) | user | P2 | An agreed requirement set to freeze |
| Integration | [`to-openspec`](to-openspec.md) | user | P1 | Coding agents that should implement from the requirements |
| Integration | [`issue-sync`](issue-sync.md) | user | P1 | Requirements that must live in Jira, GitHub Issues or Azure DevOps |
| Integration | [`reqif-bridge`](reqif-bridge.md) | user | P2 | A customer on DOORS, Polarion or Jama |
| Primitives | [`re-interview`](re-interview.md) | primitive | P0 | (used by every skill that asks questions) |
| Primitives | [`re-ids`](re-ids.md) | primitive | P0 | (used by every skill that writes a register row) |
| Primitives | [`re-templates`](re-templates.md) | primitive | P0 | (the default schema and workspace layout) |

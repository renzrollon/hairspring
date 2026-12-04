# Guide: `requirement-phrasing`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | model (the agent starts it when the task matches) | P0 | appended or updated rows in `requirements/requirements.csv` |

Skill definition: [`skills/specification/requirement-phrasing/SKILL.md`](../../skills/specification/requirement-phrasing/SKILL.md)

## What it does

It rewrites requirement-like sentences from a ticket, PRD, transcript or review finding into one EARS phrase template each (ISO 29148 style). Each statement gets one actor, one obligation verb (`shall`, `should` or `may`), measurable wording, an ID and the full attribute set. It shows a before/after table, then appends the rows to `requirements/requirements.csv` and lints them. It sets aside what is not a requirement (facts, solutions in disguise, mandates) and says where each went.

## When to use it

- A ticket, PRD, chat or candidate list holds statements that must become unambiguous and verifiable.
- You say "turn this into requirements", "write this as EARS", "rewrite with shall" or "make these testable".
- [`requirement-linter`](requirement-linter.md) flagged weak words, passive voice or a missing obligation.

**Skip it** when the input is a user story that needs acceptance criteria, or when you only need the missing numbers and not the wording.

| Instead, when... | Use |
| --- | --- |
| The input is a story to split or give acceptance criteria | [`user-story-refiner`](user-story-refiner.md) |
| A target value is missing (how fast, how many) | [`clarifying-questions`](clarifying-questions.md) or [`quality-requirements`](quality-requirements.md) |
| The statement is a mandate (regulation, platform, interface spec, deadline) | [`constraints-register`](constraints-register.md) |
| You are unsure whether a statement is a requirement, or whether it is F, Q or C | [`requirement-classifier`](requirement-classifier.md) |

## Why use it

- **Most defects are removed by construction.** A template forces a named actor, a trigger and a consequence. Vague words, hidden conditions and two requirements in one sentence do not fit.
- **No invented numbers.** An unknown value becomes `TBD` in the text plus an open question for a named owner.
- **Not everything becomes a row.** Facts stay context, "use Redis" goes to the architect, and mandates go to the constraints register.
- **Traceable.** Every row keeps its source (source ID, person and date, or `file:line`), so a reviewer can find where the statement came from.
- **Lint-clean before handoff.** The agent runs the linter on the new rows and fixes every error.

## How to use it

1. Give the agent the text: "Phrase LOY-118 as requirements." The skill starts on its own when the task matches. You can also ask for it by name: "use the requirement-phrasing skill" (Claude Code plugin: `/re-skills:requirement-phrasing`).
2. The agent reads `requirements/schema.json` (else default columns, and says so), `glossary.md` and the existing `requirements.csv` to avoid duplicates.
3. It splits the input into atomic statements and sets aside facts, solutions and mandates.
4. For each statement it picks an EARS pattern (ubiquitous, `WHEN`, `WHILE`, `WHERE`, `IF ... THEN`, or a combination), fixes the obligation verb and replaces weak words with a value or `TBD`.
5. It allocates IDs, sets Type, Source, Priority, `Status=draft` and a Rationale, and shows the before/after table.
6. After you confirm, it appends the rows and lints them.

**Non-interactive runs:** the rows are written directly with `Status=draft`, followed by the IDs written and every open question.

```mermaid
flowchart TD
  A["Ticket, PRD, chat or finding"] --> B["Read schema, glossary, requirements.csv"]
  B --> C["Split into atomic statements"]
  C --> D{"A requirement<br/>to phrase?"}
  D -- "no" --> E["Set aside: context, design, constraint"]
  D -- "yes" --> F["Pick EARS pattern and obligation verb"]
  F --> G["Weak word to value or TBD plus question"]
  G --> H["IDs and attributes, show before/after"]
  H --> I["Append rows, run linter"]
  I --> J["requirement-linter, testability-check"]
```

## Example (loyalty-points sample)

**Input.** Ticket LOY-118 from Mei Tan (SH-01), 2026-10-28: "After a member pays at the till, the app should quickly show the new balance. Points will be added once the purchase is processed. If something goes wrong with the fraud check the points are held. All members should get a push notification and an email when points are added. Use Redis to cache balances."

**Before and after (trimmed):**

| Original | Rewritten | Pattern | Requirement |
| --- | --- | --- | --- |
| "quickly" | WHEN the loyalty service posts points for a purchase, the updated balance shall be available to the customer mobile app within TBD seconds. | Event-driven, quality | R-024 |
| "Points will be added once the purchase is processed" | Not a requirement as written (`will` = fact); covered by R-001 to R-019 | n/a | n/a |
| "If something goes wrong with the fraud check the points are held" | IF the fraud engine places a hold on a purchase, THEN the loyalty service shall keep the points of that purchase in pending state until the fraud engine releases the hold. | Unwanted behavior | R-025 |
| "All members should get a push notification and an email" | Split into R-026 (push) and R-027 (email); "All" removed | Event-driven x2 | R-026, R-027 |
| "Use Redis to cache balances" | Not a requirement: a design decision, routed to the platform tech lead (SH-08) | n/a | n/a |

**Row appended to `requirements.csv`:**

```csv
R-024,Q,"WHEN the loyalty service posts points for a purchase, the updated balance shall be available to the customer mobile app within TBD seconds.",S-06 (LOY-118),should,draft,"""Quickly"" in LOY-118 needs a measurable target; open question Q1 to SH-01."
```

**Open questions:** Q1 how many seconds (SH-01); Q2 push, email or both (SH-01, SH-07); Q3 do opted-out members still get transactional notifications (SH-04). **Lint:** 0 errors, 1 info (`open-tbd` on R-024).

Full example: [`skills/specification/requirement-phrasing/examples/`](../../skills/specification/requirement-phrasing/examples/)

## What comes next

- [`requirement-linter`](requirement-linter.md) on the new rows, then [`testability-check`](testability-check.md) to add verification methods. [`requirements-review`](requirements-review.md) checks the set.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with every `TBD`, [`glossary`](glossary.md) with new terms, [`requirement-classifier`](requirement-classifier.md) when the F/Q/C call was unclear, and [`constraints-register`](constraints-register.md) with mandates found.

# Guide: `requirement-classifier`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Foundations | model (the agent starts it when the task matches) | P1 | `requirements/classification.md` |

Skill definition: [`skills/foundations/requirement-classifier/SKILL.md`](../../skills/foundations/requirement-classifier/SKILL.md)

## What it does

It sorts requirement-like statements by the concern they address: functional (F), quality (Q) or constraint (C). It also flags what is not a requirement: facts, `will` statements, goals and solutions in disguise. Each row gets flags such as `compound` or `weak-word`, a first Kano guess and the skill it goes to next. Each run appends a batch to `requirements/classification.md`.

## When to use it

- A PRD section, ticket, transcript, interview capture, `candidates.csv` or pasted list mixes requirements with facts and design ideas.
- Someone asks "is this a requirement?", "functional or non-functional?" or "sort these".
- Before [`requirement-phrasing`](requirement-phrasing.md), [`quality-requirements`](quality-requirements.md) or [`constraints-register`](constraints-register.md), so every statement lands in the right place.

**Skip it** when the statements are already sorted and typed.

| Instead, when... | Use |
| --- | --- |
| The statements are sorted and need rewriting into EARS with IDs | [`requirement-phrasing`](requirement-phrasing.md) |
| A quality requirement is needed but the target value is missing | [`quality-requirements`](quality-requirements.md) or [`clarifying-questions`](clarifying-questions.md) |
| You need a ranked backlog | [`prioritization`](prioritization.md) |

## Why use it

- **Mixed input is the norm.** One PRD paragraph can hold a business rule, a performance wish, a vendor date and a database choice. Sending all four to the same place yields untestable requirements and unagreed design decisions.
- **Sorted by concern, not by "what" versus "how".** A short test decides: must the system make it true, does someone outside the team restrict it, is it about how well?
- **Solutions in disguise are caught.** A technology choice nobody mandated becomes a `solution` row with an open question about the need behind it and a named architect.
- **A `will` statement stays a fact** until its source says it is binding.
- **The register stays clean.** The skill never adds rows to `requirements.csv`. It changes existing rows only when you ask and confirm.

## How to use it

1. Give the agent the statements: "Sort these into requirements before we phrase them." You can also name it: "use the requirement-classifier skill" (Claude Code plugin: `/re-skills:requirement-classifier`).
2. The agent loads `schema.json`, `glossary.md` and `requirements.csv`. If `classification.md` exists, it appends a new batch and never edits earlier ones.
3. It splits the input into one row per statement, quoted as given, with a `Source` and, if one exists, a `Ref`.
4. It applies the concern test, adds flags, guesses Kano for F and Q requirements only, and fills `Next`.
5. It shows the batch table and a summary line. You confirm, then it appends the batch.
6. Open questions (`unclear`, `goal`, `missing-value`, `mandate-unconfirmed`) each get an owner.
7. Optional: ask it to correct existing rows, for example `R-020 Type Q to F`. It changes only `Type` (and `Kano`) after you confirm.

**Non-interactive runs:** it writes the batch directly and keeps every judgment call visible in `Concern` and `Flags`.

```mermaid
flowchart TD
  A["Statement"] --> B{"Must the system<br/>make it true?"}
  B -- "no" --> C["fact, goal or unclear"]
  B -- "yes" --> D{"Restricted from outside<br/>or an unmandated design choice?"}
  D -- "mandated" --> E["Constraint C"]
  D -- "unmandated" --> F["solution: ask for the need"]
  D -- "neither" --> G{"About how well?"}
  G -- "yes" --> H["Quality Q"]
  G -- "no" --> I["Functional F"]
```

## Example (loyalty-points sample)

**Input.** Prompt: "Sort these into requirements before we phrase them." The text is `docs/prd-earning.md` section 4, written by Mei Tan (SH-01) on 2026-10-30, 14 statements.

**Rows from the batch (trimmed):**

| # | Statement | Verdict | Type | Flags | Next |
| --- | --- | --- | --- | --- | --- |
| 1 | "Members earn 1 point per SGD 1 spent, rounded down per purchase." | requirement | F | rule, no-obligation | requirement-phrasing |
| 2 | "Today members collect points with a plastic card at the till." | fact | - | current-state | none |
| 4 | "The balance must update within a few seconds after a purchase." | requirement | Q | weak-word, missing-value | quality-requirements |
| 5 | "Use Redis to cache balances so the app is fast." | solution | Q | weak-word | SH-08 (architect); clarifying-questions |
| 6 | "Transaction data must be kept for 7 years (Finance, policy DRP-2024)." | requirement | C | - | constraints-register |
| 8 | "TillPoint will deliver POS release 2.2 with the voucher call in March." | fact | - | will, dependency | system-context |
| 11 | "Make collecting points fun so members engage more with the app." | goal | - | weak-word | clarifying-questions |
| 13 | "Points data must not leave Singapore." | requirement | C | mandate-unconfirmed | constraints-register |

**Summary:** 14 statements: 5 F, 2 Q, 3 C requirements; 1 solution; 2 fact; 1 goal; 0 unclear.

**Open questions (trimmed):**

| # | Question | Owner |
| --- | --- | --- |
| 2 | Which balance response time, at which load, is the cache meant to achieve? | SH-08 |
| 4 | Which law or company policy requires points data to stay in Singapore? | SH-04 |
| 6 | Which measurable outcome stands for "fun" and "engage more"? | SH-01 |

Full example: [`skills/foundations/requirement-classifier/examples/`](../../skills/foundations/requirement-classifier/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) with the `requirement` rows. [`quality-requirements`](quality-requirements.md) with Q rows that lack a target. [`constraints-register`](constraints-register.md) with C rows.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with `unclear`, `goal` and `missing-value` rows, to [`conflict-detector`](conflict-detector.md) with rows flagged `conflict?`, and to [`glossary`](glossary.md) with words the glossary lacks.

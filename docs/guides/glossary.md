# Guide: `glossary`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Foundations | model (the agent starts it when the task matches) | P0 | `requirements/glossary.md` |

Skill definition: [`skills/foundations/glossary/SKILL.md`](../../skills/foundations/glossary/SKILL.md)

## What it does

It builds and maintains the project's shared vocabulary. It mines candidate terms from docs, code and ticket exports, finds homonyms (one word, several senses) and synonyms (two words, one thing), and drafts one-sentence definitions. Each row in `requirements/glossary.md` has a term, definition, synonyms, homonym notes, abbreviation, owner, status and source.

## When to use it

- A repo or domain is new to the team.
- Requirements, stories or tickets use a word nobody has defined.
- Code and docs name the same thing differently ("customer" in code, "member" in the T&C).
- Someone asks "what do we mean by X?", "define our terms", "build a glossary" or "ubiquitous language".
- Before you write requirements that another team will read.

**Skip it** when you only need business objects as a diagram, or you are unsure whether a sentence is a requirement at all.

| Instead, when... | Use |
| --- | --- |
| You need entities, attributes and multiplicities as a diagram | [`domain-model`](domain-model.md) (it reads this glossary) |
| You are unsure whether a sentence is a requirement, a fact or a design idea | [`requirement-classifier`](requirement-classifier.md) |
| A definition depends on a number nobody has given | [`clarifying-questions`](clarifying-questions.md) |

## Why use it

- **Most misunderstandings are about words.** "Account" means a login to support, a ledger to finance and a points balance to the product owner. One meaning per term removes that.
- **Evidence for every row.** Each term has a `Source` (`file:line`, `S-nn` or `SH-nn` with date). Unknown meanings stay `TBD`, never a plausible guess.
- **Owners decide, not the agent.** A definition is `agreed` only after its named owner confirms it. Existing `agreed` rows never change silently.
- **Homonyms and synonyms get resolved.** Each case is logged as a finding with evidence and an owner.
- **No rules hidden in definitions.** An expiry period or a threshold is a requirement candidate, so the skill routes it out of the definition.

## How to use it

1. Ask for it: "Build a glossary from docs/, src/ and the ticket export." You can also name it: "use the glossary skill" (Claude Code plugin: `/re-skills:glossary`).
2. The agent reads `requirements/schema.json`, any existing `glossary.md`, `stakeholders.md` (for owners) and `requirements.csv`. If the `domain-modeling` skill from mattpocock/skills left a file, it imports those terms as `proposed`.
3. It runs `scripts/mine_terms.py` over the paths you named (or `README.md`, `docs`, `src`, the register and stories) to count candidate terms. Without Python it searches for capitalized nouns, class names, enum values and acronyms.
4. It keeps terms a newcomer could misread, compares their senses across sources, and drafts definitions.
5. It shows the new and changed rows and the findings. You confirm, then it writes `requirements/glossary.md`, sorted by term.
6. It re-runs the miner with `--only-new` and names the candidates it dropped on purpose.

**Non-interactive runs:** rows are `candidate` or `proposed`, never `agreed`. Unresolved homonyms, synonyms and unknown definitions go to Open questions with an owner role.

```mermaid
flowchart TD
  A["Docs, code, tickets"] --> B["Mine candidate terms"]
  B --> C["Select terms a newcomer could misread"]
  C --> D{"Same word, several senses<br/>or several words, one sense?"}
  D -- "yes" --> E["Qualified rows or preferred term<br/>plus a finding"]
  D -- "no" --> F["Draft one-sentence definition"]
  E --> F
  F --> G["Show rows, you confirm"]
  G --> H["Write requirements/glossary.md"]
  H --> I["Owners confirm: proposed to agreed"]
```

## Example (loyalty-points sample)

**Input.** Prompt: "Build a glossary from docs/, src/ and the support ticket export." No glossary exists. Sources include `docs/programme-notes.md` (from the T&C draft, S-01), `src/loyalty/models.py` (a `Customer` class) and the support ticket export.

**Rows from the Terms table (trimmed):**

| Term | Definition | Synonyms / homonym notes | Owner | Status |
| --- | --- | --- | --- | --- |
| Member | A person registered in the Harbourline Rewards programme who earns and redeems points. | customer (code: `Customer` class; tickets LOY-204, LOY-205), account holder (LOY-202): avoid | SH-01 | proposed |
| Purchase | A completed sale to a member, at the POS or in the app, that can earn points. | "Transaction" also names a Points transaction; say Purchase for the sale. | SH-02 | proposed |
| Member app account | The sign-in identity a member uses for the customer mobile app. | One of three senses of "account"; never write "account" alone. | SH-05 | proposed |
| Liability account | The finance general-ledger account in which unredeemed posted points are booked. | Another sense of "account". | SH-03 | proposed |
| Tier | TBD | | SH-01 | candidate |

**Findings:**

| # | Kind | Words | Proposed resolution | Owner |
| --- | --- | --- | --- | --- |
| 1 | homonym | account | Three qualified terms: Member app account, Staff account, Liability account | SH-01 |
| 2 | synonym | member, customer, account holder | Preferred term Member, because the T&C draft uses it; renaming the `Customer` class is a code change for the tech lead | SH-01 (term), SH-08 (code) |
| 4 | abbreviation clash | PO | Write Product owner and Purchase order out | SH-01 |
| 6 | rule in definition | points expiry | The expiry period is a business rule; route it to `requirement-classifier` | SH-01 |

**Open question:** Which tiers exist, and what moves a member from one tier to another? Owner SH-01. "Tier rules are not final" in the programme notes, so the definition stays `TBD`.

Full example: [`skills/foundations/glossary/examples/`](../../skills/foundations/glossary/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) and [`user-story-refiner`](user-story-refiner.md) use the preferred terms. [`domain-model`](domain-model.md) checks terms against classes.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with each `TBD` definition and open homonym or synonym decision, and to [`requirement-classifier`](requirement-classifier.md) with business rules found inside definitions.

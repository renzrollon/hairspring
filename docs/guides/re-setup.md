# Guide: `re-setup`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Foundations | user (a person starts it with `/re-setup [defaults]`; Claude Code plugin: `/re-skills:re-setup`; Codex: `$re-setup`) | P1 | `requirements/README.md`, `requirements/schema.json` |

Skill definition: [`skills/foundations/re-setup/SKILL.md`](../../skills/foundations/re-setup/SKILL.md)

## What it does

It configures a repository's requirements workspace in one short interview: at most 8 questions, each with a recommended answer. It picks the process facets (linear or iterative, prescriptive or explorative, customer-specific or market-oriented), the work products to keep, the change authority, the ID scheme, the attribute schema and a Definition of Ready. It writes `requirements/README.md` and `requirements/schema.json`, and an empty `requirements/requirements.csv` (header only) if none exists.

## When to use it

- The repo has no `requirements/` folder yet.
- You type `/re-setup`, or say "set up requirements for this repo" or "how much process do we need?".
- A team starts a new service, tender or product and wants every re-skills skill to follow one process.
- The process changes, for example a fixed-price contract becomes an agile product.

**Skip it** when the workspace exists and you only need one more attribute, lifecycle state or audience view.

| Instead, when... | Use |
| --- | --- |
| You need another attribute, lifecycle state or audience view | [`attribute-schema`](attribute-schema.md) |
| You need shared definitions of domain words | [`glossary`](glossary.md) |
| You need to decide what the system does and what it talks to | [`system-context`](system-context.md) |
| You need the next free ID or an attribute check on rows | [`re-ids`](re-ids.md) |

## Why use it

- **One process for all skills.** Every skill writes to `requirements/` and reads `schema.json`. Without a decision up front you get either ceremony nobody reads or notes nobody can trace.
- **Short.** Target: under 10 minutes, two rounds of four questions. `/re-setup defaults` asks nothing and records the recommendations as `defaults accepted by <name>, <date>`.
- **Evidence before questions.** The agent skims `README*`, `CONTRIBUTING*`, `docs/`, `.github/` and any contract, tender or compliance files first. The recommended answer cites `file:line`.
- **Guard rails.** IDs stay opaque, the seven required attributes stay required, and an ID prefix never changes once IDs of that kind exist. Only a named person moves a requirement to `agreed`.
- **Safe re-runs.** On an existing `schema.json` it shows a key-by-key diff and writes only after you confirm. Keys added by `attribute-schema` are kept.

## How to use it

1. Run `/re-setup`, or `/re-setup defaults` to accept every recommendation.
2. The agent lists IDs already in use, loads the default schema and skims the repo for process evidence.
3. **Batch A, facets (4 questions):** time, purpose, target, criticality. Reply `yes` or correct individual answers.
4. It derives the work products to keep (`yes`, `later`, `no`), the change authority, extra attribute columns and Definition of Ready items.
5. **Batch B, configuration (4 questions):** change authority, work products, IDs and attributes, Definition of Ready. Each is prefilled. Anything else you raise goes to the README's Open questions.
6. It checks each requested change against the guard rails and tells you which rule a request breaks.
7. After confirmation it writes both files, parses `schema.json` as JSON and runs the `re-ids` check.
8. The final message gives the four facet choices, the change authority, files written, open questions and the next step.

**Non-interactive runs:** each facet takes the evidence-based recommendation, is marked `assumed`, and every assumption becomes an open question owned by the product owner. It never changes an ID scheme or the required attributes.

```mermaid
flowchart TD
  A["/re-setup"] --> B["Skim repo for process evidence"]
  B --> C["Batch A: 4 facet questions"]
  C --> D["Derive work products,<br/>change authority, DoR"]
  D --> E["Batch B: 4 configuration questions"]
  E --> F["Check guard rails"]
  F --> G["Write README.md and schema.json"]
  G --> H["Verify JSON and re-ids check"]
  H --> I["glossary, system-context, stakeholder-map"]
```

## Example (loyalty-points sample)

**Input.** Wei Jie Chua (SH-08, platform tech lead) ran `/re-setup` on 2026-11-03. Evidence: `README.md:5` ("Scrum, two-week sprints"), `README.md:7` (product owner Mei Tan), `docs/compliance.md:3` (PDPA, and 7-year retention under policy DRP-2024). No contract or tender documents.

**Batch A, answered "Yes to all four":**

| # | Facet | Recommended | Evidence |
| --- | --- | --- | --- |
| A1 | Time | iterative | `README.md:5` |
| A2 | Purpose | explorative | No contract or tender documents |
| A3 | Target | customer-specific | `README.md:7` |
| A4 | Criticality | PDPA; DRP-2024 | `docs/compliance.md:3` |

**Batch B answers:** change authority is Mei Tan (anything in a release baseline needs a CR she approves). Defaults plus a `Links` column. Definition of Ready: drop the explorative item, add "member-facing text is reviewed by Marketing (SH-07)".

**Resulting `schema.json` (excerpt):**

```json
"process": {
  "lifecycle": "iterative",
  "approach": "explorative",
  "target": "customer-specific",
  "change_authority": "product-owner"
}
```

**Resulting README (excerpt):**

| Work product | Path | Kept | Why |
| --- | --- | --- | --- |
| Stories | `requirements/stories/` | yes | Iterative |
| Trace matrix | `requirements/trace/` | yes | Criticality named: audit evidence |
| Specification document | `requirements/spec/` | no | Neither linear nor prescriptive |
| Models | `requirements/models/` | later | Trigger: a flow, structure or state too complex for sentences |

Open questions left: must the data protection officer (SH-04) co-approve changes to requirements that touch personal data, and is a baseline cut for every production release?

Full example: [`skills/foundations/re-setup/examples/`](../../skills/foundations/re-setup/examples/)

## What comes next

- Run [`glossary`](glossary.md) to start `requirements/glossary.md` from the repo, then [`system-context`](system-context.md) and [`stakeholder-map`](stakeholder-map.md).
- Re-run `/re-setup` when a facet changes, for example when one customer becomes a market. Use [`attribute-schema`](attribute-schema.md) for audience views and extra attributes.

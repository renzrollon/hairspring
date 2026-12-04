# Guide: `source-inventory`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Scope | model (the agent starts it when the task matches) | P1 | `requirements/sources.csv` |

Skill definition: [`skills/scope/source-inventory/SKILL.md`](../../skills/scope/source-inventory/SKILL.md)

## What it does

It keeps one register of everything requirements come from: people, documents (regulations, policies, contracts, terms, specifications, ticket exports) and systems in operation. Each source gets a stable ID (`S-nn`) that requirements cite in their `Source` column. For each source it also plans the elicitation technique, rates relevance and tracks whether the source was already elicited.

## When to use it

- A project starts and you need to know "where do requirements come from?" or "what should we read or who should we ask?".
- `stakeholders.md` or `context.md` was just written and its people, documents and systems need to become sources.
- A requirement cites a document or person that is not registered, or `re-lint` reports `unregistered-source`.
- You want to plan elicitation: which source gets an interview, a workshop, document analysis or system archaeology.

**Skip it** when there is nothing to register yet: no named person, document or system. "Best practice" and "the internet" are not sources, and the agent will not register them.

| Instead, when... | Use |
| --- | --- |
| You need influence, interest and representatives for each stakeholder | [`stakeholder-map`](stakeholder-map.md) |
| You want the candidate requirements inside a document, codebase or ticket export | [`artifact-mining`](artifact-mining.md) |
| You want coverage from sources to requirements to tests | [`traceability-matrix`](traceability-matrix.md) |

## Why use it

- **A requirement without a recorded source cannot be checked or defended.** The register gives backward traceability something to point at.
- **The elicitation plan is explicit.** Each source has a technique from a fixed list, so nobody interviews a person when a document would do.
- **Only identifiable sources get in.** A source is a named person, a titled document or a named system that someone can find again. Unknown versions, paths and owners stay `TBD`, never guessed.
- **IDs never move.** Existing rows keep their ID. A source that stops mattering is set to `retired` with a reason.
- **You see the coverage gaps.** The agent lists IDs cited but not registered, sources marked `elicited` that nothing cites, and `high` relevance sources still `planned`.

## How to use it

1. Name what you have: "Complete the source register and plan elicitation for each source." The skill starts when the conversation matches. You can also ask for it by name: "use the source-inventory skill" (Claude Code plugin: `/re-skills:source-inventory`).
2. The agent reads `sources.csv`, `stakeholders.md`, `context.md` and the `Source` column of `requirements.csv` and `candidates.csv`.
3. It collects candidate sources, keeps only identifiable ones, and merges duplicates: one row per document version, stakeholder and system.
4. It picks a technique per source (`interview`, `workshop`, `questionnaire`, `observation`, `apprenticing`, `document-analysis`, `system-archaeology`, `feedback-analysis`, `reuse`), sets relevance, and sets Status `planned`. Status becomes `elicited` only with evidence in Notes.
5. It allocates new IDs, checks coverage, and shows the new and changed rows.
6. After you confirm, it writes `requirements/sources.csv` and validates IDs. Stakeholders with representative `TBD` get no row yet; they are listed in the final message.

**Non-interactive runs:** the agent registers only identifiable sources, keeps unknowns `TBD` and ends with the coverage findings and open questions, each with an owner role.

```mermaid
flowchart TD
  A["stakeholders.md, context.md,<br/>cited Source values"] --> B["Collect candidate sources"]
  B --> C{"Named person, titled<br/>document or named system?"}
  C -- "no" --> D["Do not register; ask for the real source"]
  C -- "yes" --> E["One row per version, person, system"]
  E --> F["Pick technique, relevance, status"]
  F --> G["Allocate S-nn, check coverage"]
  G --> H["Write sources.csv"]
  H --> I["artifact-mining, interview-guide,<br/>traceability-matrix"]
```

## Example (loyalty-points sample)

**Input.** On 2026-11-04 Wei Jie Chua (SH-08) says: "The stakeholder map is done. Complete the source register and plan elicitation for each source." The register holds S-01 to S-07 with only names and versions.

**Part of the register after the run:**

| ID | Source | Technique | Relevance | Status | Note |
| --- | --- | --- | --- | --- | --- |
| S-01 | Harbourline Rewards programme terms and conditions (draft v3) | document-analysis | high | planned | Binding for members once published |
| S-03 | Support ticket export (loyalty category) | feedback-analysis | medium | planned | 1240 tickets; best available member voice until SH-10 has a proxy |
| S-04 | Legacy loyalty module: stored procedures and nightly batch scripts | system-archaeology | high | planned | Version and Contact `TBD`; nobody knows who maintains it |
| S-06 | Mei Tan (SH-01) | interview | high | elicited | Interview I-01 on 2026-10-27; cited by R-023 to R-027 |
| S-07 | Arjun Pillai (SH-02) | observation; interview | high | elicited | Store visit and interview I-02 on 2026-10-30; no requirement cites it yet |

S-08 to S-13 are new rows for SH-03 to SH-08.

**Not registered:** SH-09, SH-10, SH-11 and SH-12 (no named representative yet) and the interface documentation of the Relay CRM, fraud engine, notification provider and data warehouse (no document or owner known). Both end up as open questions.

**Coverage check:** S-07 is elicited but uncited, so run `requirement-phrasing` on the I-02 notes. S-01, S-02, S-04 and S-05 are high relevance and still planned: run `artifact-mining`. The interviews with S-08, S-09, S-10 and S-13 need `/interview-guide`.

Full example: [`skills/scope/source-inventory/examples/`](../../skills/scope/source-inventory/examples/)

## What comes next

- [`artifact-mining`](artifact-mining.md) for rows planned as `document-analysis`, `system-archaeology`, `feedback-analysis` or `reuse`.
- [`interview-guide`](interview-guide.md), [`elicitation-workshop`](elicitation-workshop.md), `/questionnaire-builder` or `/observation-protocol` for the other techniques.
- [`traceability-matrix`](traceability-matrix.md) reads the register for backward trace, and [`requirement-linter`](requirement-linter.md) re-checks `unregistered-source`.
- Feeds back to [`stakeholder-map`](stakeholder-map.md) when a source needs a stakeholder who is not mapped.

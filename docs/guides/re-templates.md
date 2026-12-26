# Guide: `re-templates`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Primitives | primitive (not started by people; other skills call it) | P0 | `requirements/schema.json` |

Skill definition: [`skills/_primitives/re-templates/SKILL.md`](../../skills/_primitives/re-templates/SKILL.md)

## What it does

It is the single place where the catalogue's file shapes are defined: the default `requirements/schema.json`, the headers of `requirements.csv` and `candidates.csv`, a layout that says which skill owns which file under `requirements/`, and the rules for evidence files in `references/evidence-files.md`. Every skill that creates a work product uses it, so all skills write the same columns to the same places.

## When it runs

You do not start this skill. Another skill uses it when it needs to create a file, check where a file belongs, or fall back to defaults because `schema.json` does not exist yet.

| Skill | When it uses re-templates |
| --- | --- |
| [`re-setup`](re-setup.md) | Starts from the default `schema.json` and creates a header-only `requirements.csv` |
| [`attribute-schema`](attribute-schema.md) | Lists it as an input: the defaults it extends with attributes, states or views |
| [`re-ids`](re-ids.md) | Reads ID prefixes, digits and required attributes |
| [`interview-guide`](interview-guide.md), [`elicitation-workshop`](elicitation-workshop.md), [`observation-protocol`](observation-protocol.md) | Follow `evidence-files.md` when they write their file under `requirements/elicitation/` |
| [`artifact-mining`](artifact-mining.md) | Reads those files, and takes the mask tokens and row-label rules from `evidence-files.md` |

| Instead, when... | Use |
| --- | --- |
| You want to set up a repo with a tailored process | [`re-setup`](re-setup.md) |
| You want to add attributes, lifecycle states or audience views | [`attribute-schema`](attribute-schema.md) |
| You want an ID | [`re-ids`](re-ids.md) |

## Why it exists

- **One definition of every file.** The layout names the path and the owning skill for each work product, so two skills never keep two versions of the same register.
- **Same columns everywhere.** CSV headers follow `attributes.columns` from the schema, in order, with LF line endings and UTF-8.
- **Works before setup.** With no `schema.json`, the defaults apply and the calling skill creates only the files it emits, then recommends `/re-setup`.
- **One set of rules for evidence files.** `references/evidence-files.md` defines the row labels (`C`/`T`, `W`/`N`, `O`), clean-verbatim wording, `[unclear]` and `[illegible]`, the one list of mask tokens, consent (a record only with `record agreed`), corrections and what the verifier scans. The technique skills and `artifact-mining` point to it instead of repeating it.
- **Your choices win.** Values in your `requirements/schema.json` override the defaults key by key. Defaults are never silently changed.

## What you will see

1. The agent looks for `requirements/schema.json` at the repo root. If it names another `workspace`, that folder is used.
2. It resolves defaults: no schema means `assets/schema.json` as is; with a schema, your values win key by key.
3. It looks up the work product in the layout, creates parent folders and starts the new file from the matching template.
4. When it writes CSV, it uses the schema's column order, then any optional columns already present.
5. Before a technique skill writes an interview, workshop or observation file, it reads `references/evidence-files.md` for the row labels, masks and consent rules.

**How to influence it.** Run [`re-setup`](re-setup.md) for the process choices, or [`attribute-schema`](attribute-schema.md) for extra columns. Both write to `requirements/schema.json`, which this skill always respects. Do not edit the vendored copies of `assets/schema.json` in other skills.

```mermaid
flowchart TD
  A["Skill must write a file"] --> B{"requirements/schema.json<br/>exists?"}
  B -- "no" --> C["Use default assets/schema.json"]
  B -- "yes" --> D["Your values win key by key"]
  C --> E["Look up path and owner<br/>in workspace layout"]
  D --> E
  E --> F["Create folders, start from template"]
  F --> G["Write with schema column order"]
```

## Example (loyalty-points sample)

**Default header** in `assets/requirements.csv`:

```csv
ID,Type,Text,Source,Priority,Status,Rationale
```

**Sample workspace header** after setup added two optional columns, in schema order:

```csv
ID,Type,Text,Source,Priority,Status,Rationale,Verification,Owner
```

**Lines from the workspace layout:**

| File | Owning skill | Holds |
| --- | --- | --- |
| `requirements/glossary.md` | `glossary` | Term table plus homonym and synonym findings |
| `requirements/requirements.csv` | `requirement-phrasing` | The register of requirement statements (F, Q, C), appended by every emitting skill through `re-ids` |
| `requirements/classification.md` | `requirement-classifier` | Classified statements |
| `requirements/elicitation/questions-<topic>.md` | `clarifying-questions` | Question batches, answers with person and date, assumptions |
| `requirements/elicitation/interview-<role>.md` | `interview-guide` | Guide; evidence: transcript (record agreed only), capture sheet, summary |
| `requirements/candidates.csv` | `artifact-mining` | Candidate requirements CAN-nnn with source quotes; mined from code, documents and evidence files |

The default `candidates.csv` header is `ID,Statement,Type,Technique,Source,Location,Quote,Disposition,Reason,Owner,Kano,Requirement`; the sample's own `candidates.csv` uses the same one.

## What comes next

- [`re-ids`](re-ids.md) allocates IDs for the rows about to be written.
- [`artifact-mining`](artifact-mining.md) mines the evidence files into `requirements/candidates.csv`.
- Feeds back to [`re-setup`](re-setup.md) when the defaults do not fit the team's process.

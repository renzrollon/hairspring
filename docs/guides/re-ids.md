# Guide: `re-ids`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Primitives | primitive (not started by people; other skills call it) | P0 | IDs and attribute-complete rows in any register |

Skill definition: [`skills/_primitives/re-ids/SKILL.md`](../../skills/_primitives/re-ids/SKILL.md)

## What it does

It allocates IDs (`R-001`, `S-01`, `CR-001`, ...) and validates that every row has the required attributes before a skill saves it. IDs are unique and never reused. Unknown attribute values are `TBD`, never a guess.

## When it runs

You do not start this skill. Any skill that writes new rows calls it. Examples:

| Skill | Step | ID kind |
| --- | --- | --- |
| [`requirement-phrasing`](requirement-phrasing.md) | Allocate IDs and attributes | `requirement` |
| [`clarifying-questions`](clarifying-questions.md) | Turn answers into requirements | `requirement` |
| [`stakeholder-map`](stakeholder-map.md) | Allocate IDs | `stakeholder` |
| [`re-setup`](re-setup.md) | Read the workspace; verify at the end | all kinds (list, check) |

Other callers include `source-inventory`, `artifact-mining`, `conflict-detector`, `conflict-to-decision`, `change-impact`, `requirements-review` and `system-context`. You can also ask the agent directly: "what is the next free requirement ID?"

| Instead, when... | Use |
| --- | --- |
| You want to change ID prefixes, attributes or lifecycle states | [`attribute-schema`](attribute-schema.md) (or [`re-setup`](re-setup.md) for a new repo) |
| You want to check wording quality | [`requirement-linter`](requirement-linter.md) |

## Why it exists

- **Tracing and change impact need stable IDs.** An ID cited in a commit, a test name or a story only works if it is never reused or renumbered.
- **No clean-up later.** Every row starts with the seven minimum attributes: `ID, Type, Text, Source, Priority, Status, Rationale`.
- **Withdrawn IDs count.** The next free ID takes the highest number in the registers, including withdrawn IDs, IDs that are only cited, and (unless disabled) git commit messages.
- **New requirements start as `draft`** unless a named person agreed them.

## What you will see

1. The calling skill asks for the next IDs, for example `re_ids.py next --kind requirement --count 3` (or `re-lint ids next`). The script prints one ID per line.
2. It fills `ID, Type, Text, Source, Priority, Status, Rationale` on each row, using `TBD` where nobody has given a value, and adds an open question for each.
3. Before saving, it runs `re_ids.py check <file>`. Exit code 1 lists duplicate IDs, malformed IDs or empty required attributes; the calling skill fixes them first. Exit code 2 means the file or `schema.json` could not be parsed.
4. Without Python it searches `requirements/` for the prefix by hand and adds one to the highest number.

**How to influence it.** Prefixes, digit counts, required attributes and enum values come from `requirements/schema.json`, which [`re-setup`](re-setup.md) writes and [`attribute-schema`](attribute-schema.md) extends. Ask for `--workspace <path>` if the workspace is not `requirements/` at the repo root, and `--no-git` if the enclosing repository's commits are not about this system.

```mermaid
flowchart TD
  A["Skill needs new rows"] --> B["re-ids next: allocate IDs"]
  B --> C["Fill required attributes,<br/>TBD where unknown"]
  C --> D["re-ids check on the file"]
  D --> E{"Findings?"}
  E -- "yes, exit 1" --> F["Fix duplicates, bad IDs,<br/>empty attributes"]
  F --> D
  E -- "no" --> G["Save the register"]
  G --> H["requirement-linter"]
```

## Example (loyalty-points sample)

The sample register `examples/loyalty-points/requirements/requirements.csv` ends at `R-039`, and its columns are `ID,Type,Text,Source,Priority,Status,Rationale,Verification,Owner`. Asking for the next requirement ID in that workspace returns `R-040`.

Rows as written by the loyalty-points run (trimmed):

| ID | Type | Source | Priority | Status | Rationale |
| --- | --- | --- | --- | --- | --- |
| R-021 | F | BRIEF.md:25 | TBD | draft | Support agents look up members in the admin console (context.md rows 11 and 12). |
| R-026 | F | S-14 | should | draft | PRD line 24 asks for a push on voucher issue; the benefit is open question Q5. |
| R-027 | Q | SH-02 | must | draft | Checkout must not get slower (BRIEF.md:74). |

Two things to notice. `Priority` is `TBD` where nobody stated one. `Status` is `draft` because no named person has agreed any row. Allocation is also per kind: a new change request gets the next `CR-nnn`, a new source the next `S-nn`.

## What comes next

- [`requirement-linter`](requirement-linter.md) on the rows just written, then [`traceability-matrix`](traceability-matrix.md), which finds IDs cited in commits and tests.
- Feeds back to [`attribute-schema`](attribute-schema.md) when a team needs a new ID kind or attribute.

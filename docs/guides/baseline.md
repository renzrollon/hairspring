# Guide: `baseline`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Management | user (you start it with `/baseline`; Claude Code plugin: `/re-skills:baseline`; Codex: `$baseline`). Argument hint: `[create NAME \| diff OLD NEW \| notes OLD NEW]` | P2 | `requirements/baselines/<name>.json`, `requirements/baselines/<name>-notes.md` |

Skill definition: [`skills/management/baseline/SKILL.md`](../../skills/management/baseline/SKILL.md)

## What it does

It freezes the requirements register at one point in time. The manifest lists every requirement ID with its version, status, type, priority and a hash of its text, and can carry a git tag `req-<name>`. It also compares two baselines, or a baseline against the working register, and writes release notes in which every change cites its change request or decision record. Changes without one are flagged as uncontrolled.

## When to use it

- A release, contract signature, audit or vendor hand-over needs a frozen set of requirements.
- You ask "what changed since v1.0?" or "write the requirement release notes".
- A customer asks which requirement versions a delivery covers.

**Skip it** when you only want the current register: read `requirements.csv`. Baselines are never overwritten, so do not cut one for a throwaway state.

| Instead, when... | Use |
| --- | --- |
| One pending change needs scoping and a decision | [`change-impact`](change-impact.md) |
| You want to know which requirements have tests | [`traceability-matrix`](traceability-matrix.md) |
| A customer needs the requirements in DOORS, Polarion or Jama | [`reqif-bridge`](reqif-bridge.md) |
| You want to add attributes or lifecycle states | [`attribute-schema`](attribute-schema.md) |

## Why use it

- **"What changed since we signed?" gets a factual answer.** The manifest records versions and text hashes, so a diff does not depend on memory.
- **Every change cites its decision.** The notes link each changed, status-changed or withdrawn row to a change request or decision record, or say `none found`.
- **Uncontrolled changes show up.** An agreed requirement that changed with no record is listed with a next step, before the set goes to a customer.
- **Safe by construction.** The skill never overwrites a baseline, never passes `--force`, never deletes a requirement row, and creates a git tag only when you ask. It does not push the tag.
- **Honest about the state.** It reports `draft` and `proposed` rows in the set and refuses to cut from an uncommitted register, so `git_commit` matches the content.

## How to use it

1. Run `/baseline create v1.1`, or `/baseline notes v1.0-contract v1.1`. Give the purpose, who approved it and the date as the message. The name may use letters, digits, `.`, `-` and `_`.
2. The agent reads `requirements.csv`, `schema.json`, the existing baselines and the `changes/` and `decisions/` folders.
3. It runs the pre-checks and reports them together: lint (`re-lint check`), the status mix, uncommitted changes under `requirements/`, and rows missing since the last baseline. A duplicate ID or a deleted row blocks the cut.
4. After you confirm, it cuts the baseline:

   ```sh
   re-lint baseline create v1.1 --message "January release scope, approved by Mei Tan (SH-01) 2026-11-03"
   ```

   Add `--tag` only if you want the local git tag `req-v1.1`.
5. To compare, it runs `re-lint baseline diff OLD NEW --format md` and `re-lint baseline notes OLD NEW --out requirements/baselines/<NEW>-notes.md`. NEW can be `working` for a preview that is not saved.
6. It adds the review part under the generated notes: decision links per row and the "Uncontrolled changes" table. It reports the counts and the files written.

```mermaid
flowchart TD
  A["Register: requirements.csv"] --> B["Pre-checks:<br/>lint, status mix, git clean"]
  B --> C{"Blocked?"}
  C -- "yes" --> D["Fix or restore rows first"]
  C -- "no" --> E["re-lint baseline create"]
  E --> F["baselines/NAME.json"]
  F --> G["re-lint baseline diff OLD NEW"]
  G --> H["Release notes"]
  I["changes/CR-*.md<br/>decisions/RDR-*.md"] --> H
  H --> J["Uncontrolled changes list"]
```

## Example (loyalty-points sample)

**Input.** `/baseline create v1.1` with the message "January release scope, approved by Mei Tan (SH-01) 2026-11-03", then `/baseline notes v1.0-contract v1.1`. The register is committed, `re-lint check` reports 0 errors, and no ID from `v1.0-contract` is missing.

**Manifest `v1.1` (excerpt):**

| ID | Version | Status | Type | Priority |
| --- | --- | --- | --- | --- |
| R-020 | 2 | agreed | F | must |
| R-041 | 2 | agreed | F | must |
| R-063 | 1 | withdrawn | F | must |
| R-064 | 1 | agreed | F | must |

The manifest has 9 entries, withdrawn rows included, and each also holds a `text_sha256`.

**Release notes `v1.0-contract` -> `v1.1`:** 1 added, 2 changed, 1 status changed, 1 withdrawn, 0 removed.

| Class | Row | Decision |
| --- | --- | --- |
| Added | R-064 | RDR-003 |
| Changed | R-041 (minimum 500 -> 300, Version 1 -> 2) | CR-001 |
| Changed | R-020 (Version 1 -> 2) | none found |
| Status changed | R-004 (proposed -> agreed) | none needed: agreed by Mei Tan (SH-01) 2026-10-28 |
| Withdrawn | R-063 | RDR-003 |

**Uncontrolled change.** R-020 was agreed in `v1.0-contract`, changed, and no CR or RDR names it. The notes tell you to ask Mei Tan (SH-01) who approved the rewording and to document it with `/change-impact` before v1.1 goes to TillPoint.

Full example: [`skills/management/baseline/examples/`](../../skills/management/baseline/examples/)

## What comes next

- [`change-impact`](change-impact.md) for each uncontrolled change, to document it after the fact.
- [`traceability-matrix`](traceability-matrix.md) to record trace coverage for a release baseline.
- [`reqif-bridge`](reqif-bridge.md) or [`spec-assembler`](spec-assembler.md) to hand the baselined set to a customer.
- Feeds back to [`requirement-linter`](requirement-linter.md) when the lint pre-check fails, and to [`attribute-schema`](attribute-schema.md) when you want `Version` tracked from the next baseline on.

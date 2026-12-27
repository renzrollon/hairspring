# Guide: `to-openspec`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Integration | user (you start it with `/to-openspec`; Claude Code plugin: `/re-skills:to-openspec`; Codex: `$to-openspec`). Argument hint: `[change-name] [--ids R-001,R-002 \| --status agreed] [--target openspec\|spec-kit\|interlock-brief]` | P1 | `openspec/changes/<change>/` (or `specs/<feature>/spec.md` for spec-kit, or `.claude/handoff/explore-<change>-<stamp>.md` for Interlock) |

Skill definition: [`skills/integration/to-openspec/SKILL.md`](../../skills/integration/to-openspec/SKILL.md)

## What it does

It hands agreed requirements to coding agents as an OpenSpec change folder (`proposal.md`, `tasks.md`, `specs/<capability>/spec.md`), as a spec-kit `spec.md`, or as an Interlock explore brief under `.claude/handoff/`. Functional requirements become SHALL requirements with WHEN/THEN scenarios taken from their acceptance criteria. Quality requirements and constraints go into the proposal. Every R-ID stays in headings, scenarios and tasks, so the trace survives implementation. The brief carries the same requirement blocks, fenced, for `/interlock:spec` to copy into its change, and writes nothing under `openspec/`. A gate sits in front: only agreed or explicitly selected rows, with no lint errors or TBDs unless you approve them.

## When to use it

- A reviewed set is ready to build.
- You say "hand this to OpenSpec", "make an OpenSpec proposal", "export to spec-kit" or "give Interlock a brief".
- Before `/opsx:apply`, `/speckit.plan` or `/interlock:spec` on requirements kept in `requirements/`.

**Skip it** when the set is still draft or was never reviewed. The skill never edits `requirements.csv`, never writes `openspec/specs/` and never writes `design.md`.

| Instead, when... | Use |
| --- | --- |
| The set is unreviewed | [`requirements-review`](requirements-review.md) or [`requirement-linter`](requirement-linter.md) |
| Text needs rewriting (weak words, `TBD`) | [`requirement-phrasing`](requirement-phrasing.md) |
| You want tracker issues | [`issue-sync`](issue-sync.md) |
| A customer's DOORS, Polarion or Jama needs the set | [`reqif-bridge`](reqif-bridge.md) |

## Why use it

- **Agreed requirements are not re-drafted.** The coding agent starts from the sources, decisions and IDs you already have.
- **A gate stops vague rows.** Lint errors, `TBD`, `should` or `may` obligations, rows with no scenario source and long texts are caught before anything is written. A blocked row crosses only when you approve its ID by name.
- **The trace survives.** Each requirement heading starts with its R-ID and carries `<!-- R-nnn -->`. Each task ends with its R-IDs.
- **Nothing is invented.** The text equals the register, except for the upper-cased obligation verb. The skill adds no requirements, numbers or design choices.
- **Safe re-runs.** It refuses to overwrite an existing change folder without `--force`, and it never uses `--force` on a change with ticked tasks.

## How to use it

1. Run `/to-openspec add-voucher-redemption`. The agent finds the toolkit: an `openspec/` folder means OpenSpec, a `.specify/` folder means spec-kit. The Interlock brief is chosen only when you ask for a brief or say the repository runs Interlock.
2. Confirm the selection. The default is every `agreed` row; `--ids` selects exactly the rows you name. Withdrawn, rejected, deferred and `wont` rows never go across. OpenSpec uses a verb-led kebab-case change name; spec-kit uses `NNN-short-name`.
3. The agent runs the gate and shows a table (ID, check, finding, action). It runs `re-lint check --only-ids <ids> --fail-on error` itself, because the script does not lint.
4. Generate:

   ```sh
   re-lint openspec add-voucher-redemption --ids R-040,R-041,R-042,R-085,R-100 --target openspec --skip-blocked
   ```

   Use `--target spec-kit` for spec-kit. For an Interlock brief, use `--target interlock-brief`:

   ```sh
   re-lint openspec add-voucher-redemption --ids R-040,R-041,R-042,R-085,R-100 --target interlock-brief --skip-blocked
   ```

   `--allow-tbd` and `--allow-draft` apply only to rows you approved.
5. Fill the human parts with your confirmation: `## Why`, each capability's `## Purpose`, and `## Impact`. In a brief, the agent replaces the Why, marks approved exceptions and lists rows that lint dropped, and changes nothing else.
6. Validate with `openspec validate add-voucher-redemption --strict --no-interactive`. Fix structure only, never meaning. A brief is checked against the checklist in [`interlock-brief-format.md`](../../skills/integration/to-openspec/references/interlock-brief-format.md) instead.
7. The agent shows the file tree and a trace table, and names the next command for the coding agent.

```mermaid
flowchart TD
  A["requirements.csv<br/>agreed rows"] --> B["Select and name the change"]
  B --> C{"Hand-off gate"}
  C -- "blocked" --> D["Left out, listed under<br/>Not in this change"]
  C -- "clean or approved" --> E["re-lint openspec"]
  E --> F["proposal.md, tasks.md,<br/>specs/capability/spec.md"]
  F --> G["openspec validate --strict"]
  G --> H["/opsx:apply"]
  H --> I["traceability-matrix"]
```

## Example (loyalty-points sample)

**Input.** Wei Jie Chua (SH-08), 2026-11-03: `/to-openspec add-voucher-redemption`. Five rows are `agreed`; R-043 is a draft and is not selected. OpenSpec 1.16.0 is installed. `re-lint check` reports 0 errors.

**Gate result:**

| ID | Check | Finding | Action |
| --- | --- | --- | --- |
| R-040 | none | clean; scenario from R-040.AC1 | goes across |
| R-041 | G4 | no acceptance criterion; WHEN clause present | goes across with a derived scenario |
| R-085 | none | clean (quality requirement) | goes into the proposal |

**Where each row lands:**

| ID | Type | Lands in |
| --- | --- | --- |
| R-040, R-041, R-042 | F | `specs/voucher-redemption/spec.md`; tasks 1.1 to 1.3 |
| R-085 | Q | `proposal.md`; task 2.1 |
| R-100 | C | `proposal.md`; task 2.2 |

**Output (excerpt of the spec):**

```markdown
### Requirement: R-040 Issue voucher on redemption request
<!-- R-040 -->
WHEN a member with at least 500 posted points requests a voucher in the customer mobile app, the loyalty service SHALL issue a voucher worth SGD 1 per 100 points redeemed.

#### Scenario: R-040.AC1 Member requests a voucher for 1,000 points
```

The capability name `voucher-redemption` comes from the change name without `add-`. Task 1.1 reads: "Implement R-040 Issue voucher on redemption request; verify by an automated test for scenario R-040.AC1 (R-040)". With `--target spec-kit` and the name `001-voucher-redemption`, the same selection gives `specs/001-voucher-redemption/spec.md`.

**Interlock brief (excerpt).** With `--target interlock-brief --date 2026-11-03`, the same selection gives `.claude/handoff/explore-add-voucher-redemption-20261103-000000.md`:

```markdown
## Meta

- mode: conversational-capture
- topic: Add voucher redemption: 5 requirements from requirements/requirements.csv
- created: 2026-11-03T00:00:00
- suggested_change_name: add-voucher-redemption
```

The requirement blocks sit under "Recommended Direction". The script prints the next command:

```text
next: /interlock:spec --brief .claude/handoff/explore-add-voucher-redemption-20261103-000000.md add-voucher-redemption
```

Full example: [`skills/integration/to-openspec/examples/`](../../skills/integration/to-openspec/examples/)

## What comes next

- The coding agent implements the change with `/opsx:apply add-voucher-redemption`, or `/speckit.clarify`, `/speckit.plan` and `/speckit.tasks`.
- For a brief, run `/interlock:spec --brief <path> <change>` in a session started in the root; Interlock writes the OpenSpec change from it. Always pass the path, and delete older briefs of the same change: without `--brief`, Interlock can pick up an outdated one.
- [`traceability-matrix`](traceability-matrix.md) afterwards, to confirm each R-ID has code and test evidence.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) for blocked rows, [`testability-check`](testability-check.md) for rows without a scenario source, and [`change-impact`](change-impact.md) when a re-export changes requirements that are already implemented.

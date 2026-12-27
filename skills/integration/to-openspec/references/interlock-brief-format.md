# Interlock explore brief targeted by `to-openspec`

**Checked:** 2026-12-27, against Interlock **1.27.0**, file `shared/EXPLORE-BRIEF.md` of the installed plugin. Nothing in Interlock validates a brief, so re-check this file when Interlock changes its minor or major version: a drift does not fail loudly.

This file describes the template in our own words. It does not reproduce Interlock's file.

## File and command

- Path: `<root>/.claude/handoff/explore-<change>-<YYYYMMDD>-<HHMMSS>.md`; with `--date` the time part is `000000`. Each run with a new stamp adds a file, and nothing removes the older ones.
- Without `--brief`, Interlock matches the newest brief for a change, even when the register has changed since or a later run was refused. Always pass `--brief <path>`, and delete the older briefs of a change after a new hand-off or a rollback.
- The script prints `next: /interlock:spec --brief <path> <change>`. `<path>` is relative to the root, so run the command in a session started in the root (with `--out DIR`, in `DIR`). `DIR` must be the folder that holds `openspec/`: the script also looks there for the existing specs and open changes.
- Title line: `# Explore Brief: <change>`, followed by one generated-by comment that names the register, the date, the template version, the IDs handed off and the override flags.
- Nothing under `openspec/` or `specs/` is written.

## Sections

The ten level-2 headings, in this order, with what the target puts in each and what Interlock does with it:

| Section | What the target puts there | What the reader does with it |
| --- | --- | --- |
| Meta | Six lines: `mode: conversational-capture`, `topic`, `created`, `suggested_change_name`, `related_change`, `batch_plan: none` | Takes the change name from it and checks whether a change already exists |
| Problem / Intent | The `Draft:` line, the Why drafted from the rationales, the sentence that names the files that own the requirement text: the register, and a stories file for a row that only it defines | Uses it as the intent of the proposal |
| Codebase Findings | That no source code was read, the instruction to explore, the existing capability specs a row lands in | Reads it as code evidence, so it must say that there is none |
| Critical Files | The register, the stories files that define a row or hold its criteria, `verification.csv`, `glossary.md`, `context.md` and capability specs that exist, each with a reason | Opens these first |
| Options Considered | One line: the requirements fix what to build; design options are the implementer's | Does not reopen what to build |
| Recommended Direction | The copy rule, one fenced block per capability, the Constraints and Quality Requirements table, the Traceability table | Writes the delta specs, proposal and tasks from it |
| Assumptions Made | `- Dn (agent_resolved): <text> Evidence: <pointer>` for each capability name and for derived scenarios, or `None.` | Each becomes an `agent_resolved` ledger row with its id kept; a row without evidence is invalid and blocks |
| Pending Clarifications | `- Dn (needs_human): <text>` for each overridden row, or `None.` | Each becomes a `needs_human` ledger row with its id kept |
| Risks / Gaps | The not-explored line, the warnings of the run, the `Not in this change` table or `None.` | Carries the risks into the design |
| Spec Ready Checklist | Five items, four ticked; the last (residual unknowns) unticked | Reads the unticked item as an open gap |

When a brief matches, Interlock skips its own explore step and reopens code only for gaps or contradictions. That is why the first item of the copy rule, and Codebase Findings again, tell the reader to explore the code. The seven items of the copy rule are fixed wording; `assets/interlock/explore-brief.md` holds them.

## Fences

Each capability has one subsection, `### Capability` with the name and `(new)` or `(existing)`, the line naming `specs/<capability>/spec.md`, and one `markdown` fence that holds `## ADDED Requirements` and `## MODIFIED Requirements`, each only when it has a row. The fence is one backtick longer than the longest run of backticks inside it, and never shorter than four.

## Limit

The `wide-change` warning fires when the functional rows span more than 8 capabilities. Interlock 1.27.0 publishes this limit as `maxChangeCapabilities`. Split the selection with `--ids`.

## Checklist for step 7

- [ ] The ten headings of the table above are there, once each and in order, and no other level-2 heading is outside a fence.
- [ ] Meta has its six lines.
- [ ] Recommended Direction opens with the seven copy-rule items, numbered 1 to 7 and unchanged.
- [ ] Every requirement block is inside a fence and carries its R-ID in the heading and in the `<!-- R-nnn -->` anchor; no quality or constraint row is in a fence.
- [ ] The `D` numbers run in one sequence, assumptions first, then clarifications; every assumption ends with `Evidence:`.
- [ ] The Spec Ready Checklist has four items ticked and the last one unticked.

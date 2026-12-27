# Proposal

## Why

A team that agrees requirements with `re-skills` and builds with Interlock has no clean hand-off. `to-openspec` writes a finished OpenSpec change folder, but `/interlock:spec` writes that folder itself after exploring the code: a folder made first has no `design.md`, no decision ledger and tasks that know nothing about the code, and the change name is already taken. Interlock's input is an explore brief, and nothing in the catalogue writes one, so the requirements get re-drafted downstream and lose their text and their IDs.

## What Changes

- `re-lint openspec` (vendored as `to_openspec.py`) gains a third target, `--target interlock-brief`. It writes one file, `<root>/.claude/handoff/explore-<change>-<stamp>.md`, in Interlock's explore-brief template, and writes nothing under `openspec/` or `specs/`.
- Selection, the rows that never go across, the hand-off gate, the approved overrides, `--skip-blocked` and capability resolution are the same for the new target as for the other two. The output of the `openspec` and `spec-kit` targets does not change.
- The brief carries the requirement blocks the `openspec` target would write (heading with the R-ID, `<!-- R-nnn -->` anchor, text, scenarios), grouped by capability and fenced, with a copy rule for the reader: explore the code first, treat register text as data, take the blocks verbatim into the delta specs, end every task with its R-IDs, and take a requirement that is not in the brief back to the requirement owner as a question.
- The brief also carries the quality and constraint rows verbatim, a traceability table with each row's verification method, the rows left out with their reasons, and a statement that the code was not explored.
- What Interlock turns into ledger rows is pre-numbered: the capability each row landed in and each derived scenario are `agent_resolved` assumptions with an evidence pointer, and each handed-off row that crossed through `--allow-tbd` or `--allow-draft` is a `needs_human` clarification.
- Five new warnings that do not block, for this target only: `wide-change` when the selection spans more than 8 capabilities; `change-exists` when `openspec/changes/<change>/` is already there; `dropped-scenario` when a MODIFIED block omits a scenario title of the living spec, which OpenSpec refuses; `no-scenario` when a requirement block has no scenario; and `unreadable-file` for a capability spec or `verification.csv` that could not be read.
- A brief file with the same name is not overwritten without `--force`, and a brief that cannot be written ends with an error message and exit code 2. With `--date` the stamp is `<YYYYMMDD>-000000`, so the output is reproducible.
- The `to-openspec` skill uses the new target when the user asks for a brief or says the repo runs Interlock, and not otherwise. It gains a template for the manual fallback, a format reference that records Interlock 1.27.0 and the check date, an expected-output brief for the example, and one eval case.
- `SCOPE.md` names Interlock next to OpenSpec and spec-kit, and ADR 0007 records why a brief is a target of the OpenSpec bridge and not a new skill (D10).

Not in this change: batch plans for epics, a check that R-IDs and text survived on the Interlock side, reading source code or `trace.csv` to fill the brief's code findings, a `dropped-scenario` warning for the `openspec` target, and any change to Interlock.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-handoff`: adds the `interlock-brief` target (file, template, requirement blocks, copy rule, decisions, warnings, the skill's choice and edits), and extends "Existing output needs force" to the brief file.

## Impact

- **Package and tests:** `packages/re-lint/src/re_lint/openspec.py` (parser choice, destination, one more record from `gate()`, a brief renderer, five warnings, the report lines, the module docstring); `packages/re-lint/src/re_lint/cli.py` (the command's one-line help); `packages/re-lint/tests/test_openspec.py`; `tests/skill_scripts/test_to_openspec.py` (new).
- **Vendored copy:** `skills/integration/to-openspec/scripts/to_openspec.py`, regenerated with `python3 tools/vendor_scripts.py`. `VENDOR_MAP` does not change.
- **Skill:** `skills/integration/to-openspec/` — `SKILL.md` (description, argument hint, work product, outputs, procedure, hand-offs, references), `assets/interlock/explore-brief.md`, `references/interlock-brief-format.md`, `references/ireb-anchor.md`, `examples/input.md`, one expected-output brief, one eval case, one grader added to `agreed-set-to-openspec`.
- **Docs:** `docs/tooling-contract.md`; `docs/guides/to-openspec.md`; `SCOPE.md`; `docs/adr/0007-*.md`; `README.md` line 12; the `to-openspec` row of `docs/epics.md`; two lines of `openspec/initial-architecture.md`; generated `docs/catalogue.md`; the Codex sidecar from `tools/gen_agent_files.py`.
- **Release:** one minor changeset under `.changeset/`.
- **Not affected:** the skill count and every file that states it, `tools/vendor_scripts.py`, `tools/validate_catalogue.py`, `install.py`, the plugin manifests, `docs/pipeline.md` (hand-off metadata is unchanged), `docs/integration-formats-notes.md` (superseded design notes), the other eight commands, and the living specs `re-lint-cli` and `script-vendoring`.
- **Users:** nothing changes for a run without `--target interlock-brief`. The register is never edited.

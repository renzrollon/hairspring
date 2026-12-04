# script-vendoring Specification

## Purpose
`tools/vendor_scripts.py` copies the stdlib-only `re-lint` modules from `packages/re-lint/src/re_lint/` into the `scripts/` folder of every skill that needs them, so a skill installed on its own can still run its checks (ADR 0004). It also copies the schema template into the skills that ship it and generates the requirement-linter rule reference from the lint rule registry. A `--check` mode lets CI fail on drift between the package and the vendored copies without writing anything.

## Requirements
### Requirement: Vendoring map
The system SHALL copy each of the nine package modules in `VENDOR_MAP` (`tools/vendor_scripts.py`) to a fixed target filename in the `scripts/` folder of a fixed set of skills, for example `lint.py` to `lint_requirements.py` in requirement-linter, requirement-phrasing and requirements-review. The map MUST match the "Vendoring map" table in `docs/tooling-contract.md`.

#### Scenario: Module vendored into each mapped skill
- **WHEN** the tool runs and `packages/re-lint/src/re_lint/lint.py` and the skill folders `requirement-linter` and `requirement-phrasing` exist
- **THEN** each of those skills gets `scripts/lint_requirements.py` containing the vendored text of `lint.py`

#### Scenario: Map and contract agree
- **WHEN** the test suite runs
- **THEN** every `VENDOR_MAP` row and the schema row are found as rows of the "Vendoring map" table in `docs/tooling-contract.md`, or the test fails

#### Scenario: Full map
- **WHEN** every source module and target skill exists
- **THEN** the copies are: `ids.py` to `re_ids.py` (re-ids); `tracing.py` to `trace_matrix.py` (traceability-matrix, change-impact); `baseline.py` to `baseline.py` (baseline); `views.py` to `views.py` (attribute-schema); `prioritize.py` to `prioritize.py` (prioritization); `reqif_io.py` to `reqif_bridge.py` (reqif-bridge); `openspec.py` to `to_openspec.py` (to-openspec); `issues.py` to `issue_sync.py` (issue-sync); plus `lint.py` as above

### Requirement: Skill discovery
The system SHALL treat every directory matching `skills/<stage>/<skill>/` as a target skill named `<skill>`, whether or not it has a `SKILL.md`, skipping skill folders whose name starts with `.` or `_` and stage folders whose name starts with `.`. Stage folders starting with `_` (such as `skills/_primitives/`) MUST be searched. When two stages hold a skill folder with the same name, the first in sorted path order SHALL be used.

#### Scenario: Half-written skill still receives scripts
- **WHEN** `skills/management/traceability-matrix/` exists without a `SKILL.md` and `tracing.py` exists in the package
- **THEN** the tool writes `skills/management/traceability-matrix/scripts/trace_matrix.py`

#### Scenario: Primitive skill is a target
- **WHEN** `skills/_primitives/re-ids/` exists
- **THEN** it receives `scripts/re_ids.py`

### Requirement: Shared reader alongside each copy
The system SHALL write a vendored copy of `reqio.py` as `scripts/reqio.py` next to every vendored module in every target skill that receives one. If `packages/re-lint/src/re_lint/reqio.py` does not exist, the system MUST record a warning and vendor nothing at all (no modules, no `schema.json`, no `rules.md`).

#### Scenario: reqio.py placed with the module
- **WHEN** `ids.py` is vendored into `re-ids`
- **THEN** `skills/_primitives/re-ids/scripts/reqio.py` exists and carries the VENDORED header naming `reqio.py`

#### Scenario: Missing shared reader
- **WHEN** `reqio.py` is absent from the package
- **THEN** the tool reports the warning "source module ... reqio.py not found; nothing vendored" and plans no files

### Requirement: VENDORED header and normalization
The system SHALL produce each vendored copy as: the source's shebang line (or `#!/usr/bin/env python3` when the source has none), then the line `# VENDORED from packages/re-lint/src/re_lint/<module> by tools/vendor_scripts.py; do not edit.`, then a line telling the reader to change the package module and run `python3 tools/vendor_scripts.py`, then the rest of the source. CRLF line endings MUST be converted to LF, and files MUST be written with LF newlines in UTF-8.

#### Scenario: Header after an existing shebang
- **WHEN** `lint.py` starting with `#!/usr/bin/env python3` is vendored
- **THEN** line 1 of `lint_requirements.py` is the shebang, line 2 is the VENDORED line naming `lint.py`, line 3 is a comment, and the remainder equals `lint.py` after its first line

#### Scenario: Source without shebang and with CRLF
- **WHEN** a source text `import sys\r\nprint(1)\n` is vendored as `x.py`
- **THEN** the result starts with `#!/usr/bin/env python3` followed by the VENDORED line for `x.py`, and contains no carriage return

### Requirement: Schema asset copy
The system SHALL copy `skills/_primitives/re-templates/assets/schema.json` unchanged as text (no header added, not marked executable) to `assets/schema.json` in the `re-setup` and `attribute-schema` skills. When the source file or a target skill is missing, the system MUST record a warning instead.

#### Scenario: Schema copied into re-setup
- **WHEN** the tool runs with the schema template and `skills/foundations/re-setup/` present
- **THEN** `skills/foundations/re-setup/assets/schema.json` has the same text as the template

### Requirement: rules.md generation from the lint rule registry
The system SHALL generate `skills/validation/requirement-linter/references/rules.md` by importing the package's `lint.py` standalone and rendering a `GENERATED` document with one table row per `lint.RULES` entry (ID, severity, summary, example, fix hint), guidance prose, the three word lists and configuration notes. A failed import, missing `lint.py` or missing `requirement-linter` skill MUST yield a warning and no `rules.md`, not a crash.

#### Scenario: Every registered rule appears
- **WHEN** the tool runs with `lint.py` and the `requirement-linter` skill present
- **THEN** `rules.md` contains a row `| \`<id>\` | <severity> |` for every rule in `lint.RULES`, and the weak-word list includes entries such as `as soon as possible`

#### Scenario: Broken lint.py
- **WHEN** importing `lint.py` raises an exception
- **THEN** the tool records "could not import lint.py to generate rules.md: <Type>: <message>" as a warning and does not write `rules.md`

### Requirement: Write mode
Without `--check`, the system SHALL write every planned file whose current content differs (creating parent folders), set the executable bit on vendored scripts, delete orphaned vendored copies, and print one line per change (`wrote:`, `chmod +x:`, `removed orphan:`) followed by `vendor_scripts: N file(s) in sync (M change(s))`, with paths shown relative to the repository root. Files whose content already matches MUST NOT be rewritten.

#### Scenario: Refresh after a package edit
- **WHEN** a package module has changed and the tool runs without flags
- **THEN** the affected vendored copies are rewritten and a subsequent `--check` exits 0

### Requirement: Executable bits
On POSIX systems, the system SHALL mark every vendored `.py` copy (modules and `reqio.py`) executable by adding user, group and other execute bits when the user execute bit is missing; `schema.json` and `rules.md` MUST NOT be made executable. On non-POSIX systems file modes SHALL be neither set nor checked.

#### Scenario: Lost exec bit is drift and is restored
- **WHEN** a vendored script's mode is changed to 0644 and `--check` runs
- **THEN** `--check` reports `not executable: <path>` and exits 1, and a following write run restores the user execute bit

### Requirement: Check mode reports drift and writes nothing
With `--check`, the system SHALL compare every planned file against disk without writing, printing one line per problem: `missing:`, `stale:`, `not executable:` (POSIX only) or `orphaned vendored copy:`. Any problem MUST add a summary asking the user to rerun the tool and commit, and exit 1; otherwise it exits with the strict-mode status. Disk text is read with universal newlines, so a CRLF-only difference is not reported (untested).

#### Scenario: Check before vendoring
- **WHEN** `--check` runs on a tree where nothing has been vendored
- **THEN** it exits 1 and creates no `scripts/` folder

#### Scenario: Local edits and source changes are drift
- **WHEN** a vendored copy is hand-edited, `rules.md` is hand-edited, a copied `schema.json` is deleted, or a package module changes after vendoring
- **THEN** `--check` prints `stale:` or `missing:` lines for the affected paths and exits 1

### Requirement: Orphan detection and removal
The system SHALL treat as orphaned any `*.py` file in a present target skill's `scripts/` folder that the current plan does not produce and whose first 400 characters contain the VENDORED marker and `tools/vendor_scripts.py`. `--check` MUST report orphans as drift and write mode MUST delete them; files without the marker MUST NOT be touched. Since a target skill's folder is managed even when its source module is missing, existing copies of a missing module become orphans.

#### Scenario: Renamed module leaves an orphan
- **WHEN** `skills/_primitives/re-ids/scripts/old_name.py` carries the VENDORED header and `helper.py` beside it does not
- **THEN** `--check` reports `orphaned vendored copy` and exits 1, and a write run deletes `old_name.py` and keeps `helper.py`

### Requirement: Missing sources and targets warn unless strict
The system SHALL report each missing source module or missing target skill on stderr as `vendor_scripts: warning: ...` and continue with what exists. With `--strict` the same messages MUST be labeled `error` and the exit status MUST be 1 when any such message exists, in both write and check mode.

#### Scenario: Partial catalogue without strict
- **WHEN** `tracing.py` and the `traceability-matrix` skill are missing and the tool runs without `--strict`
- **THEN** stderr contains warnings for both, and the run (and a clean `--check`) exits 0

#### Scenario: Partial catalogue with strict
- **WHEN** the same tree is checked with `--check --strict` and has no drift
- **THEN** stderr contains `error: source module ...` and the exit code is 1

### Requirement: Quiet flag and exit codes
The system SHALL accept `-q`/`--quiet`, which suppresses the change lines and summary in write mode and the "up to date" summary in check mode; warnings, drift lines and the drift summary MUST still be printed. Exit codes SHALL be 0 for success, 1 for drift or a strict failure, and 2 when `packages/re-lint/src/re_lint` does not exist under the root (printing `vendor_scripts: error: ... not found` on stderr) or on an argparse usage error.

#### Scenario: Missing package directory
- **WHEN** the tool runs against a root without `packages/re-lint/src/re_lint`
- **THEN** it exits 2

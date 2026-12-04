# id-management Specification

## Purpose
`re-lint ids` allocates, lists and structurally checks the identifiers used across a requirements workspace (requirements, sources, stakeholders, decisions, change requests and other kinds). It is implemented in `packages/re-lint/src/re_lint/ids.py` and vendored unchanged as `skills/_primitives/re-ids/scripts/re_ids.py`, which imports a sibling `reqio.py`. It is stdlib-only and exits 0 when everything is fine, 1 when `check` reports findings, and 2 on usage, schema or parse errors.

## Requirements
### Requirement: Schema-driven ID kinds
The system SHALL take the set of ID kinds, and each kind's `prefix` and `digits`, from the `ids` object of the loaded schema. The loaded schema is deep-merged over the built-in defaults, so a schema that overrides one kind keeps every other default kind. The default kinds are `requirement` (`R-`, 3 digits), `source` (`S-`, 2), `stakeholder` (`SH-`, 2), `interview` (`I-`, 2), `candidate` (`CAN-`, 3), `conflict` (`CF-`, 2), `decision` (`RDR-`, 3), `open-decision` (`D-`, 2), `change` (`CR-`, 3) and `finding` (`F-`, 2). The system MUST format an allocated or normalized ID as the prefix followed by the number zero-padded to at least `digits` digits. The system MUST treat an ID as well-formed when it is the prefix followed by `digits` or more digits, unless the kind defines a custom `pattern`. A custom `pattern` replaces that well-formedness test in `check` only; `next` and `list` always search by prefix.

#### Scenario: Custom prefix and digits
- **WHEN** the workspace schema sets `requirement` to prefix `REQ-` with 4 digits and the register holds `REQ-0041`
- **THEN** `re-lint ids next --no-git` prints `REQ-0042`

#### Scenario: Unknown kind is rejected
- **WHEN** `--kind bogus` is passed to `next` or `list`
- **THEN** the command writes `re-lint ids: error: unknown ID kind 'bogus'; choose from ...` to stderr and exits 2

### Requirement: Prefix matching ignores lookalike IDs
The system SHALL find IDs of a kind in text only where the prefix is not directly preceded by a letter, digit, underscore or hyphen, and the digit run is not directly followed by a letter or digit. Group 1 of the match is the number. Any number of digits matches, so `R-12` and `R-012` both match and count as number 12.

#### Scenario: Longer prefixes do not count as a shorter kind
- **WHEN** a file contains `CR-090 touches R-002; PR-50 merged.`
- **THEN** `next` for `requirement` prints `R-003`, and `next --kind change` prints `CR-091`

### Requirement: Next allocates past the highest number in use
The `next` action SHALL print, one per line, the next `--count` IDs (default 1) of `--kind` (default `requirement`). It MUST start at one more than the highest number of that kind found anywhere in the scanned text. Withdrawn and rejected IDs, and mentions in any file (not only the kind's register), count toward the highest number. When nothing is found, allocation starts at 1. Gaps are never filled.

#### Scenario: Empty workspace
- **WHEN** `re-lint ids next --no-git` runs in a workspace with no requirement IDs
- **THEN** it prints `R-001` and exits 0

#### Scenario: Withdrawn and referenced IDs block reuse
- **WHEN** the register holds `R-001` and a withdrawn `R-007`, a decision file mentions `R-012 (rejected)`, and `next --count 3 --no-git` runs
- **THEN** it prints `R-013`, `R-014` and `R-015`

#### Scenario: Zero padding follows the kind's digits
- **WHEN** `sources.csv` holds `S-01` and `S-09`
- **THEN** `next --kind source` prints `S-10`, and `next --kind stakeholder` prints `SH-01` when no stakeholder IDs exist

#### Scenario: Count below one
- **WHEN** `next --count 0` runs
- **THEN** the command reports `--count must be at least 1` and exits 2

### Requirement: Workspace file scanning
When scanning for `next` and `list`, the system SHALL walk every file under the workspace folder recursively, in sorted directory and file-name order. It MUST skip the directories `.git`, `.hg`, `.svn`, `__pycache__`, `node_modules`, `.venv` and `venv`, files larger than 5 MiB, files with a NUL byte in their first 8192 bytes, and files it cannot stat or open. It MUST read files as UTF-8, replacing undecodable bytes. A workspace path that does not exist is not reported as an error: it yields no files, so `next` starts at 1.

#### Scenario: Binary files are ignored
- **WHEN** a file under the workspace contains a NUL byte in its first 8192 bytes and the text `R-900`
- **THEN** `R-900` does not affect `next` or `list`

#### Scenario: Missing workspace folder
- **WHEN** `next --workspace DIR --no-git` names a folder that does not exist
- **THEN** it prints the kind's first ID (for example `R-001`) and exits 0

### Requirement: Git log messages count toward the highest number
Unless `--no-git` is passed, `next` SHALL also scan the full message of every commit reachable from any ref (`git log --all --format=%B`). The log is run from the repository root found from the workspace: the nearest ancestor holding `.git`, else the nearest holding a `requirements/` folder, else the workspace itself. The scan covers the whole repository history, not only commits that touched the workspace. If git is missing, times out after 60 seconds, fails to start, or exits non-zero, the system MUST silently treat the log as empty. `list` and `check` never read git.

#### Scenario: Commit message cites a higher ID
- **WHEN** the register holds only `R-001` and a commit message reads `feat: export CSV (R-044)`
- **THEN** `next` prints `R-045`, and `next --no-git` prints `R-002`

### Requirement: Workspace and schema resolution
Every action SHALL accept `--workspace DIR` and `--schema FILE`. If `--schema` names a file that does not exist, the system MUST report `--schema: file not found: FILE` and exit 2. With `--workspace`, the schema is `--schema` if given, else `<workspace>/schema.json`, else `<repo root>/requirements/schema.json`, else the built-in defaults. Without `--workspace`, the workspace is `<repo root>/<schema workspace>`, where the repo root is found from the current directory and `<schema workspace>` is the schema's `workspace` value (default `requirements`). The schema there is `--schema` if given, else `<repo root>/requirements/schema.json`, else the defaults. A schema file that is not valid JSON or not a JSON object MUST produce an error on stderr and exit 2.

#### Scenario: Explicit workspace outside the repository
- **WHEN** `next --workspace DIR --no-git` runs and `DIR/requirements.csv` holds `R-020`
- **THEN** it prints `R-021`

#### Scenario: Malformed schema
- **WHEN** `--schema` points at a file containing invalid JSON
- **THEN** stderr shows `re-lint ids: error: <file>: invalid JSON: ...` and the exit code is 2

### Requirement: Check validates ID registers structurally
The `check` action SHALL read each register's first table that has an `ID` column. Later tables in a Markdown file are treated as views and ignored. The kind is detected as the schema kind whose well-formedness pattern matches the most non-empty `ID` values. With no matches, a `.csv` file falls back to `requirement` and any other file is skipped. For each row, the system MUST report `missing-attribute` when `ID` is empty and `invalid-id` when it does not match the kind's pattern. It MUST report `duplicate-id` when the exact same ID string of the same kind was already seen earlier in the same run, in the same or another file. For the `requirement` kind, when the file is named `requirements.csv` or the table has a `Text` column, the system MUST also report each `schema.attributes.required` column missing from the header (at the header line) and each required attribute left empty in a row. Any non-empty value, including `TBD`, counts as filled. Duplicate detection compares raw strings, so `R-12` and `R-012` are not reported as duplicates of each other.

#### Scenario: Clean register
- **WHEN** `requirements.csv` holds complete rows `R-001` and `R-002`
- **THEN** `check` prints `re-lint ids: no findings in 2 rows` and exits 0

#### Scenario: Duplicate, malformed and incomplete rows
- **WHEN** the register holds `R-001` twice, `R12`, and `R-003` with an empty `Source`
- **THEN** `check` exits 1 and reports `duplicate-id R-001: R-001 is already defined at <file>:<line>`, `invalid-id R12`, and `missing-attribute R-003: required attribute "Source" is empty`

#### Scenario: TBD counts as filled
- **WHEN** a requirement row has `Priority` set to `TBD`
- **THEN** `check` reports no finding for that row

#### Scenario: Kind detected for a source register
- **WHEN** `check sources.csv` runs on rows `S-01`, `S-01`, `S-2`
- **THEN** it exits 1 with `duplicate-id S-01` and `invalid-id S-2`

### Requirement: Check default targets and file-name IDs
With no `PATH` arguments, `check` SHALL check whichever of `requirements.csv`, `sources.csv`, `stakeholders.md`, `candidates.csv` and `conflicts.md` exist in the workspace. Files among these without an `ID` table are skipped. It SHALL also check the file names in `decisions/` (kind `decision`) and `changes/` (kind `change`) when those folders exist and the kind is in the schema. A file whose name starts with the prefix followed by digits counts as one checked row, and a second file with the same number (padding ignored) is reported as `duplicate-id` at line 1 of the later file in sorted order. File names are not checked for `invalid-id`. When explicit `PATH` arguments are given, only those files are checked and the folders are not. A missing file, or a file with no table having an `ID` column, MUST exit 2. When no default register and neither folder exists, the system MUST exit 2 with `no ID registers found under <workspace> ...; pass PATH`.

#### Scenario: Duplicate decision numbers
- **WHEN** `decisions/` contains `RDR-001-other.md` and `RDR-001-points-expiry.md`
- **THEN** `check --format github` exits 1 with `::error file=requirements/decisions/RDR-001-points-expiry.md,line=1,title=re-lint duplicate-id::RDR-001: ...`

#### Scenario: Nothing to check
- **WHEN** `check` runs in a workspace with none of the default registers and no `decisions/` or `changes/` folder
- **THEN** it exits 2

#### Scenario: Explicit file without an ID table
- **WHEN** `check notes.md` runs on a Markdown file with no tables
- **THEN** it reports `no table with an 'ID' column` and exits 2

### Requirement: Check output formats and exit codes
`check` SHALL support `--format text|json|github` (default `text`). Every finding has severity `error` and the fields `rule`, `severity`, `id`, `file`, `line` and `message`. Findings are sorted by file, then line. Text output prints `<file>:<line>: error <rule>[ <id>]: <message>` per finding, then a summary line: `re-lint ids: N error(s) in M row(s)`, or `re-lint ids: no findings in M row(s)` when there are none. JSON output prints `{"tool": "re-lint ids", "rows_checked": M, "findings": [...]}` with no summary. GitHub output prints one `::error file=...,line=...,title=re-lint <rule>::<id>: <message>` annotation per finding, percent-escaping `%`, CR and LF (and `:` and `,` in properties), with no summary. File paths are shown relative to the current directory with forward slashes, or absolute when outside it. The exit code MUST be 1 when there is any finding and 0 otherwise.

#### Scenario: Missing header column in JSON
- **WHEN** `requirements.csv` has only the columns `ID`, `Type` and `Text`, and `check --format json` runs
- **THEN** the findings include the message `required column "Source" is missing from the header`

### Requirement: List shows every ID with its defining location
The `list` action SHALL print every ID found in workspace files for every schema kind, or only `--kind KIND`, ordered by kind in schema order and then by number. Occurrences are normalized to the zero-padded form, so `R-12` and `R-012` are listed as one ID. The defining location is the first occurrence in the kind's home register (`requirements.csv`, `sources.csv`, `stakeholders.md`, `candidates.csv` or `conflicts.md`). Kinds without a home register (for example `decision`, `change`, `interview`) use the first occurrence in scan order. File names are not treated as occurrences, so a decision file whose body never mentions its own ID is not listed. Text output prints `<id>\t<file>:<line>`, followed by `\t(+N reference[s])` when the ID occurs elsewhere too. `--all` prints one `<id>\t<file>:<line>` line per occurrence instead. `--format json` prints an array of `{id, kind, file, line, occurrences: [{file, line}]}`. `list` MUST exit 0 whenever it completes, including when nothing is found.

#### Scenario: Defining line and reference count
- **WHEN** the register holds `R-002` and a withdrawn `R-010`, and `stories/earn.md` mentions both
- **THEN** `list --kind requirement` prints `R-002\trequirements/requirements.csv:2\t(+1 reference)` and `R-010\trequirements/requirements.csv:3\t(+1 reference)`

#### Scenario: All occurrences
- **WHEN** `list --kind requirement --all` runs on the same workspace
- **THEN** the output includes the line `R-002\trequirements/stories/earn.md:1`

#### Scenario: JSON across kinds
- **WHEN** `list --format json` runs without `--kind`
- **THEN** the array includes entries of kind `requirement` and kind `source`

### Requirement: Error handling and exit codes
The system SHALL require an action (`next`, `check` or `list`); argparse rejects a missing action or bad arguments with exit 2. Usage errors and any `ValueError`, `OSError` or `KeyError` raised while running an action MUST be written to stderr as `re-lint ids: error: <message>` and exit 2. A `BrokenPipeError` while writing output MUST end the command with exit 0.

#### Scenario: No action
- **WHEN** `re-lint ids` runs with no arguments
- **THEN** argparse exits with code 2

#### Scenario: Missing explicit register
- **WHEN** `check missing.csv` names a file that does not exist
- **THEN** stderr shows `re-lint ids: error: file not found: missing.csv` and the exit code is 2

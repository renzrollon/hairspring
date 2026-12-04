# baselines Specification

## Purpose
`re-lint baseline` (module `packages/re-lint/src/re_lint/baseline.py`, vendored into the `baseline` skill as `scripts/baseline.py`) cuts named, immutable snapshots of the requirement register as JSON manifests, optionally tagged in git. It diffs two snapshots, or a snapshot against the working register, into five change classes, and writes Markdown release notes from that diff. This spec records the behavior as built; where the code and `docs/tooling-contract.md` disagree, the code is described.

## Requirements
### Requirement: Baseline manifest location and content
The system SHALL write `re-lint baseline create NAME` to `<workspace>/baselines/NAME.json` as UTF-8 JSON, indented 2 spaces, with LF line endings and a trailing newline. The top-level keys SHALL be, in order, `name`, `created` (UTC ISO 8601 to the second, ending in `Z`), `git_commit`, `message` (the `--message` text, default empty string) and `requirements`. Each `requirements` entry SHALL hold exactly the keys `ID`, `Version`, `Status`, `Type`, `Priority` and `text_sha256`, in that order, with cell values stripped of surrounding whitespace. The workspace SHALL be `--workspace DIR` when given, otherwise `<repo root>/requirements` (or the schema's `workspace` folder); `--schema FILE` overrides `<workspace>/schema.json`. On success the command SHALL print `wrote <path> (<N> requirements, git commit <first 12 chars of the sha or "none">)`.

#### Scenario: Create writes the manifest
- **WHEN** a user runs `re-lint baseline create v1.0 --message contract` in a committed workspace holding R-001, R-002, R-003 and R-005
- **THEN** `<workspace>/baselines/v1.0.json` exists with keys `name`, `created`, `git_commit`, `message`, `requirements` in that order
- **AND** `name` is `v1.0`, `message` is `contract` and `created` ends with `Z`
- **AND** the first entry is `{"ID": "R-001", "Version": "1", "Status": "agreed", "Type": "F", "Priority": "must", "text_sha256": "<hash>"}`

### Requirement: Requirement sources, de-duplication and order
The system SHALL read requirement rows from `<workspace>/requirements.csv` and then `<workspace>/stories/*.md` (sorted by file name), keeping only rows of tables that have an `ID` column and whose `ID` matches the schema's requirement ID pattern. When the same ID appears more than once, the first occurrence SHALL win, so `requirements.csv` wins over a story file. Entries SHALL be sorted by ID using a natural key (prefix, then the first run of digits as an integer, then the suffix). `create` SHALL fail with exit code 2 when no requirement is found, and when the registers cannot be decoded as UTF-8.

#### Scenario: Entries are sorted by ID
- **WHEN** the register holds R-001, R-002, R-003 and R-005
- **THEN** the manifest's `requirements` IDs are `["R-001", "R-002", "R-003", "R-005"]`

#### Scenario: Nothing to baseline
- **WHEN** the workspace has no requirement rows
- **THEN** `create` prints `error: no requirements found in <workspace>; nothing to baseline` to stderr and exits 2

### Requirement: Whitespace-normalized text hash
The system SHALL store, for each requirement, `text_sha256` as the hex SHA-256 of the UTF-8 encoding of its `Text` cell after whitespace normalization: every run of whitespace (spaces, tabs, newlines) becomes one space and leading and trailing whitespace is dropped. An empty or missing `Text` SHALL hash as the empty string. Changes in whitespace alone SHALL NOT change the hash.

#### Scenario: Whitespace-only edits keep the hash
- **WHEN** `text_sha256` is computed for `"The app  shall\nshow it. "` and for `"The app shall show it."`
- **THEN** both hashes are equal

#### Scenario: Wording edits change the hash
- **WHEN** `text_sha256` is computed for `"The app shall show it."` and for `"The app shall hide it."`
- **THEN** the hashes differ

### Requirement: Git commit recording
The system SHALL set `git_commit` to the output of `git -C <workspace> rev-parse HEAD`. It SHALL set `git_commit` to JSON `null` when `git` is not on the PATH, the workspace is not in a git repository, the repository has no commit, or the git call fails or times out (60 seconds). When a commit was found and `git status --porcelain -- .` run in the workspace reports changes, the system SHALL print `warning: the workspace has uncommitted changes; git_commit does not include them` to stderr and still write the baseline with exit code 0. Only the workspace folder is checked for uncommitted changes, not the whole repository.

#### Scenario: Committed workspace
- **WHEN** `create v1.0` runs in a clean, committed workspace
- **THEN** `git_commit` equals `git rev-parse HEAD` and stderr has no warning

#### Scenario: Outside git
- **WHEN** `create v1` runs in a workspace that is not in a git repository
- **THEN** the manifest is written with `"git_commit": null` and the command exits 0

#### Scenario: Uncommitted changes
- **WHEN** the register has been edited after the last commit and `create v1` runs
- **THEN** the command exits 0 and stderr contains `uncommitted changes`

### Requirement: Optional git tag
The system SHALL create the lightweight git tag `req-NAME` on the recorded commit only when `--tag` is given, and SHALL print `created lightweight git tag req-NAME at <first 12 chars>`. Before writing anything, it SHALL fail with exit code 2 when `--tag` is given and no commit was found (`--tag needs a git repository with at least one commit`), or when `refs/tags/req-NAME` already exists (`git tag req-NAME already exists`), including when `--force` is also given. If the tag command itself fails after the manifest was written, the system SHALL print `error: could not create git tag req-NAME` and exit 2, leaving the manifest file in place.

#### Scenario: No tag by default
- **WHEN** `create v1` runs without `--tag`
- **THEN** `git tag -l` is empty

#### Scenario: Tag on request
- **WHEN** `create v2 --tag` runs in a committed workspace
- **THEN** the command exits 0, stdout mentions `req-v2`, and `req-v2` points at `HEAD`

#### Scenario: Tag already exists
- **WHEN** `create v2 --force --tag` runs after `req-v2` was created
- **THEN** the command exits 2 and stderr contains `already exists`

#### Scenario: Tag outside git
- **WHEN** `create v1 --tag` runs in a workspace that is not in a git repository
- **THEN** the command exits 2, stderr mentions `git repository`, and no manifest is written

### Requirement: Baseline names and immutability
The system SHALL accept a baseline name only when it matches `^[A-Za-z0-9][A-Za-z0-9._-]*$`, does not contain `..`, and does not end with `.lock` or `.`; any other name SHALL fail with exit code 2. The name `working` SHALL be rejected because it is reserved for the current workspace. When `<workspace>/baselines/NAME.json` already exists, `create` SHALL refuse with exit code 2 and a message saying baselines are immutable, unless `--force` is given, in which case the file SHALL be replaced. `create` SHALL also fail with exit code 2 when the workspace folder does not exist. The `baselines/` folder is created when missing.

#### Scenario: Refuse to overwrite
- **WHEN** `create v1` runs twice
- **THEN** the second run exits 2 and stderr contains `immutable`

#### Scenario: Force replaces
- **WHEN** `create v1 --force` runs after `v1` exists
- **THEN** the command exits 0 and `v1.json` is rewritten

#### Scenario: Invalid names
- **WHEN** `create` runs with any of `../x`, `v 1`, `a..b`, `working`, `v1.lock` or `v1.`
- **THEN** the command exits 2

### Requirement: Resolving OLD and NEW
The system SHALL resolve each of the `diff` and `notes` arguments OLD and NEW as follows: the literal `working` SHALL mean a manifest built on the fly from the current workspace (named `working`, empty `created`, `git_commit` null); otherwise the argument SHALL first be tried as a file path relative to the current directory, then as `<workspace>/baselines/<ref>.json` (or `<workspace>/baselines/<ref>` when the argument already ends in `.json`). A file that cannot be read or parsed as JSON, or that is not an object with a `requirements` list whose entries are objects with a non-empty `ID`, SHALL fail with exit code 2. When nothing is found the system SHALL exit 2 with `baseline '<ref>' not found (looked for <path>)` followed by `; existing baselines: <names>` or `; no baselines yet`. Because the path is tried first, a file in the current directory whose name equals a baseline name takes precedence over the stored baseline.

#### Scenario: Name and path are equivalent
- **WHEN** `diff v1 v2` and `diff <workspace>/baselines/v1.json v2.json` are run
- **THEN** both report the same entries

#### Scenario: Unknown baseline
- **WHEN** `diff v9 working` runs and only `v1` exists
- **THEN** the command exits 2 and stderr contains `existing baselines: v1`

#### Scenario: Broken manifest
- **WHEN** `baselines/odd.json` holds `{"name": "odd"}` and `diff odd working` runs
- **THEN** the command exits 2 and stderr contains `not a baseline manifest`

### Requirement: Diff classes
The system SHALL compare OLD and NEW by ID and assign each differing requirement exactly one class: `added` (ID in NEW only), `removed` (ID in OLD only), and otherwise, comparing `text_sha256`, `Version`, `Type`, `Priority` and `Status` as strings: `withdrawn` when Status changed and the new Status is `withdrawn` (case-insensitive), regardless of other changes; `changed` when text, Version, Type or Priority changed (any Status change is listed with it); `status-changed` when only Status changed. Requirements with no difference SHALL be omitted. Each entry SHALL list its changes in the order Text, Version, Type, Priority, Status; a Text change carries empty `old` and `new` values because only hashes are stored. Entries SHALL be sorted by natural ID order, and counts SHALL be reported for every class in the order added, changed, status-changed, withdrawn, removed, including zeros.

#### Scenario: All five classes
- **WHEN** after baseline `v1`, R-001's text, Version and Status change, R-002 becomes `withdrawn`, R-003 goes from `proposed` to `agreed`, R-004 is added and R-005 is deleted, and `diff v1 working --format json` runs
- **THEN** the classes are R-001 `changed`, R-002 `withdrawn`, R-003 `status-changed`, R-004 `added`, R-005 `removed`
- **AND** each count is 1 and R-001's change fields are `["Text", "Version", "Status"]`

#### Scenario: No changes
- **WHEN** `diff v2 working` runs right after `create v2` with no edits
- **THEN** `entries` is an empty list

### Requirement: Diff output formats
The system SHALL print the diff to stdout and exit 0. With `--format md` (the default) it SHALL print a `# Baseline diff: OLD -> NEW` heading (manifest names), a Class/Count table, and one section per class (`Added`, `Changed`, `Status changed`, `Withdrawn`, `Removed`) that says `None.` when empty. Added and removed sections SHALL show ID, Version, Status, Type and Priority; the other sections SHALL show ID and a `; `-joined change list where a text change reads `text` and an attribute change reads `<Field> <old> -> <new>` (an empty value shown as `(empty)`). With `--format json` it SHALL print an object with `old`, `new`, `counts` and `entries`, each entry holding only `ID`, `class` and `changes`.

#### Scenario: Markdown diff
- **WHEN** `diff v1 working` runs after the five-class evolution
- **THEN** stdout starts with `# Baseline diff: v1 -> working`, contains `| R-001 | text; Version 1 -> 2; Status agreed -> proposed |`, and has `## Withdrawn` and `## Removed` sections

### Requirement: Release notes
The system SHALL write Markdown release notes for `re-lint baseline notes OLD NEW` from the same diff, to stdout or, with `--out FILE`, to FILE (printing `wrote FILE`). The notes SHALL start with `# Requirement release notes: OLD -> NEW`, then a From and a To line: `the working register (not a baseline)` for `working`, otherwise `` `<name>` (<created or "unknown date">, git <first 12 chars> or "no git commit") `` plus ` - <message>` when a message is set. They SHALL then print `Summary: <n> added, <n> changed, <n> status changed, <n> withdrawn, <n> removed.` and one section per non-empty class (`Added`, `Changed`, `Status changes`, `Withdrawn`, `Removed from the register`), or `No requirement changed.` when nothing changed. Each line SHALL show the bold ID, the Title (or Text) from the current register, the Type and Priority from the manifest, the change list for changed, status-changed and withdrawn entries, the `Rationale` for withdrawn entries, and the decision-record and change-request IDs found in the current `Links` cell (prefixes from schema `ids.decision.prefix` and `ids.change.prefix`, default `RDR-` and `CR-`). The removed section SHALL end with a note that rows should be withdrawn, not deleted. When NEW is a baseline and a requirement's current text differs from NEW's hash, the notes SHALL add a note that titles and texts come from the current register.

#### Scenario: Notes against the working register
- **WHEN** `notes v1 working` runs after the five-class evolution
- **THEN** stdout starts with `# Requirement release notes: v1 -> working` and contains `Summary: 1 added, 1 changed, 1 status changed, 1 withdrawn, 1 removed.`
- **AND** it contains `- **R-004** Expiry notice (F, must). Decision: RDR-004, CR-002`
- **AND** it contains `- **R-002** Round down (F, must): Status agreed -> withdrawn. Rationale: Superseded by RDR-004. Decision: RDR-004`
- **AND** it contains `Rows should be withdrawn, not deleted`

#### Scenario: Notes to a file
- **WHEN** `notes v1 working --out notes.md` runs
- **THEN** the command exits 0 and `notes.md` holds the same text that stdout would show

#### Scenario: Short commit
- **WHEN** baseline `v1` was cut in git and `notes v1 working` runs
- **THEN** the From line contains `, git <first 12 chars of HEAD>)`

#### Scenario: Missing commit
- **WHEN** baseline `v1` was cut outside git and `notes v1 working` runs
- **THEN** the From line contains `, no git commit)`

### Requirement: Exit codes and errors
The system SHALL exit 0 on success and 2 on any usage, schema, workspace, manifest or parse error, printing `error: <message>` to stderr; argparse usage errors (a missing subcommand or argument, an unknown `--format`) SHALL also exit 2. A `--schema FILE` that does not exist SHALL exit 2. No exit code 1 is defined for this command. The module SHALL also run as a standalone script next to a copy of `reqio.py`.

#### Scenario: Standalone help
- **WHEN** `baseline.py` and `reqio.py` are copied into one folder and `python3 baseline.py --help` runs there
- **THEN** it exits 0 and the help mentions `create`

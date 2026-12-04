# register-views Specification

## Purpose
`re-lint views` (module `packages/re-lint/src/re_lint/views.py`, vendored into the `attribute-schema` skill as `scripts/views.py`) generates audience views of the requirement register. A view can be selective (a row filter), projective (a column list) and aggregating (group-by counts). Three built-in views ship with the tool, and custom views come from `schema.json`. This spec records the behavior as built; where the code and `docs/tooling-contract.md` disagree, the code is described.

## Requirements
### Requirement: Register rows and columns
The system SHALL read requirement rows from `<workspace>/requirements.csv` and then `<workspace>/stories/*.md` (sorted by file name), keeping only tables with an `ID` column and rows whose `ID` matches the schema's requirement ID pattern. When an ID repeats, the first occurrence SHALL win, so `requirements.csv` wins over a story file. The register columns SHALL be the union of the columns of every table that contributed at least one row, in first-seen order. The workspace SHALL be `--workspace DIR` when given, otherwise `<repo root>/requirements` (or the schema's `workspace` folder); `--schema FILE` overrides `<workspace>/schema.json`. When no requirement row is found the system SHALL exit 2 with `no requirements found in <workspace> (expected requirements.csv or stories/*.md)`.

#### Scenario: Story rows join the register
- **WHEN** `stories/redeem.md` holds R-040 and a duplicate R-001, and `requirements.csv` holds R-001
- **THEN** the `po` view lists R-040 and shows R-001 with the `requirements.csv` values

#### Scenario: Empty workspace
- **WHEN** `re-lint views` runs in a workspace without requirement rows
- **THEN** the command exits 2

### Requirement: Built-in views
The system SHALL provide three built-in views. `po` SHALL select rows with Type `F` or empty, show `ID`, `Title|Text`, `Status`, `Priority`, and count by `Status`. `architect` SHALL select rows with Type `Q` or `C` and Status `agreed` or `proposed`, show `ID`, `Type`, `Text`, `Status`, `Priority`, `Rationale`, and count by `Type`. `qa` SHALL select rows whose `Verification` is empty (or `TBD`/`TBC`) and whose Status is not `withdrawn` or `rejected`, show `ID`, `Type`, `Text`, `Status`, `Priority`, and count by `Type`. None of the built-in views sets `sort_by`, so they list rows in ID order.

#### Scenario: Built-in views are written
- **WHEN** `re-lint views` runs with no options
- **THEN** `<workspace>/views/po.md`, `architect.md` and `qa.md` are written
- **AND** `po.md` starts with `# Product owner view` and contains `| draft | 2 |` and `| withdrawn | 1 |`
- **AND** `architect.md` lists R-080 and R-081 and contains `| Q | 2 |`
- **AND** `qa.md` lists R-002, R-040, R-080 and R-081, counting a `TBD` Verification as empty and excluding withdrawn R-019

### Requirement: Custom views and view keys
The system SHALL read custom views from the schema's `views` object (name to definition) and SHALL let a custom view replace a built-in view of the same name. Built-in views SHALL come first in the view order, followed by custom views in schema order (a replaced built-in keeps its position). A view definition SHALL accept only the keys `title`, `description`, `filter`, `columns`, `group_by` and `sort_by`. `title` sets the heading, defaulting to `View: <name>`. `description` is accepted but not rendered anywhere in the output. `columns` defaults to the register columns (or `["ID"]` when there are none). With no `filter`, every row is selected.

#### Scenario: Custom view replaces a built-in
- **WHEN** schema `views` defines `qa` with title `QA (team)`, filter `{"Type": "C"}` and columns `["ID"]`, and `re-lint views --view qa` runs
- **THEN** `qa.md` starts with `# QA (team)` and its table holds only R-100

#### Scenario: Defaults for an untitled view
- **WHEN** a custom view `unverified-drafts` has only a filter
- **THEN** its heading is `# View: unverified-drafts` and its table header starts with `| ID | Type | Text | Source`

### Requirement: Filter conditions
The system SHALL select a row only when every filter condition holds. Cell values SHALL be stripped of surrounding whitespace and compared case-insensitively; a missing column reads as an empty cell. A condition SHALL be one of: a string or number, or a list of strings or numbers, of allowed values (`""` matches an empty cell); `{"not": [...]}` (or one value), where the cell is none of these; `{"empty": true}` or `{"empty": false}`, where the cell is empty, `TBD` or `TBC`, or is filled; `{"contains": "text"}`, a case-insensitive substring; `{"has": "tag"}` or `{"has": ["a", "b"]}`, where the cell, split on whitespace, commas and semicolons, holds at least one of these tokens. A condition object with several keys SHALL require all of them. The tooling contract's "Behavior details" row writes `{"has": true}`; the code expects a token or list of tokens, and a boolean would be matched as the token `true`.

#### Scenario: Combined conditions
- **WHEN** a view filters `{"Tags": {"has": "security"}, "Status": {"not": ["withdrawn"]}, "Text": {"contains": "SHALL"}}`
- **THEN** it selects R-080 (`performance security`) and R-081 (`security`) only
- **AND** the output shows `Filter: Tags has security; Status not in withdrawn; Text contains SHALL`

#### Scenario: Filled cell
- **WHEN** a view filters `{"Status": "draft", "Verification": {"empty": false}}`
- **THEN** it selects only R-100, whose Verification is `inspection`

### Requirement: Column fallback
The system SHALL treat a column spec `A|B` (any number of `|`-separated names) as the first non-empty value among those columns, empty when all are empty, and SHALL use the first name, `A`, as the header in both Markdown and CSV output.

#### Scenario: Title falls back to Text
- **WHEN** the `po` view renders R-001 (Title `Earn points`) and R-002 (no Title)
- **THEN** the rows read `R-001 | Earn points` and `R-002 | The app shall show the balance.` under the header `Title`

### Requirement: Group-by counts and sorting
The system SHALL, when `group_by` names a column or a list of columns, count the selected rows per value (per combination of values for a list), showing an empty value as `(empty)`, and SHALL render a `## Counts` table with one header per column plus `Count`, ordered by descending count and then by value. The system SHALL first order the selected rows by natural ID order. When `sort_by` names a column that has an enum in the schema's `attributes.enums` (for example Priority or Status), it SHALL then sort stably by position in that enum, putting values not in the enum last. For any other `sort_by` column, it SHALL sort by the lowercased cell value, and an `A|B` spec works here.

#### Scenario: Multi-column counts and enum sort
- **WHEN** a view has `group_by: ["Type", "Status"]` and `sort_by: "Priority"`, and it selects R-080 (should) and R-081 (must)
- **THEN** the output contains `| Type | Status | Count |` and `| Q | agreed | 1 |`
- **AND** R-081 is listed before R-080 because `must` precedes `should` in the Priority enum

### Requirement: Markdown output
The system SHALL render each view in Markdown, by default, as: `# <title>`; a line saying it was generated by `` re-lint views --view <name> `` from the register path (`<workspace>/requirements.csv` relative to the repo root) and should be rerun rather than edited; `- Filter: <description>` (`all requirements` when there is no filter); `- Requirements: <count>`; the `## Counts` table when grouped; and a `## Requirements` table of the projected columns, or `None.` when no row matches. Cell values SHALL have whitespace collapsed and `|` escaped.

#### Scenario: No matching rows
- **WHEN** a view's filter matches nothing
- **THEN** the `## Requirements` section reads `None.`

### Requirement: Command options and output destinations
The system SHALL generate every view (built-in and custom) when `--view` is absent. `--view` SHALL accept one or more names, may repeat, and may hold comma- or space-separated names. An unknown name SHALL exit 2 with `unknown view(s) <names>; available: <all view names>`. Files SHALL be written to `--out DIR`, defaulting to `<workspace>/views/`, as `<name>.md`, or as `<name>.csv` with `--format csv`. For each file the system SHALL print `wrote <path> (<N> requirements)`. CSV output SHALL hold only the header row and the projected rows, with no title, filter line or counts. `--stdout` SHALL print the views instead of writing files. `--list` SHALL print one line per view (name padded to 12, `custom` or `built-in` padded to 9, title) and exit 0 without reading the register.

#### Scenario: CSV to a chosen folder
- **WHEN** `re-lint views --view architect --format csv --out out` runs
- **THEN** `out/architect.csv` has the header `ID,Type,Text,Status,Priority,Rationale` followed by R-080 and R-081

#### Scenario: CSV to stdout
- **WHEN** `re-lint views --view po --format csv --stdout` runs
- **THEN** the first printed line is `ID,Title,Status,Priority`

#### Scenario: Listing views
- **WHEN** schema `views` overrides `qa` and `re-lint views --list` runs
- **THEN** the output contains `qa           custom` and `po           built-in`

### Requirement: View definition validation
The system SHALL validate every custom view in the schema before generating any view, including views not named in `--view`, and SHALL exit 2 with `error: view '<name>': <problem>` when any is invalid. It SHALL also exit 2 when schema `views` is not an object, when a view name does not match `^[A-Za-z0-9][A-Za-z0-9_-]*$` (it becomes a file name), when the definition is not an object, when it has an unknown key, when `filter` is not an object, when a filter list holds anything other than strings or numbers, when a condition object is empty or uses a key other than `not`, `empty`, `contains` or `has`, when `empty` is not a boolean, when a condition is any other type, when `columns` is not a non-empty list of non-empty strings, when `group_by` is not a string or a non-empty list of strings, and when `sort_by` or `title` is not a string. The value types under `not`, `contains` and `has` are not validated.

#### Scenario: Invalid definitions
- **WHEN** a custom view `bad` is defined as `{"filter": []}`, `{"filter": {"Type": {"in": ["Q"]}}}`, `{"filter": {"Type": {"empty": "yes"}}}`, `{"columns": "ID"}`, `{"group_by": 3}` or `{"sorted": "ID"}`, and `re-lint views --view bad` runs
- **THEN** the command exits 2 with, respectively, `'filter' must be an object`, `conditions are a value list`, `'empty' must be true or false`, `'columns' must be a non-empty list`, `'group_by' must be a column name` or `unknown key(s) sorted`

#### Scenario: Bad view name
- **WHEN** schema `views` holds a view named `../x` and `re-lint views` runs
- **THEN** the command exits 2

#### Scenario: Unknown view
- **WHEN** `re-lint views --view nope` runs without custom views
- **THEN** the command exits 2 and stderr contains `available: po, architect, qa`

### Requirement: Unknown column warning and exit codes
The system SHALL, for each generated view, warn on stderr (`warning: view '<name>' uses column(s) not in the register or schema: <names>`) when its filter, columns (each `|` part) or group_by name a column that is neither in the register nor in the schema's `attributes.columns` or `attributes.optional`, and SHALL still generate the view and exit 0. A `sort_by` column is not checked. The system SHALL exit 0 on success and 2 on usage, schema or view-definition errors (including argparse usage errors and a missing `--schema` file), printing `error: <message>` to stderr. The module SHALL also run as a standalone script next to a copy of `reqio.py`.

#### Scenario: Typo in a filter column
- **WHEN** a custom view filters on `Stauts` and `re-lint views --view x --stdout` runs
- **THEN** the command exits 0, stderr mentions `Stauts`, and the output reads `None.`

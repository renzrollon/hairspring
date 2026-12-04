# issue-sync Specification

## Purpose
`re-lint issues plan|push|pull` (vendored as `skills/integration/issue-sync/scripts/issue_sync.py`) syncs requirement rows in the workspace registers with GitHub Issues (through the `gh` CLI), Jira Cloud (REST v3) and Azure DevOps (REST 7.1). `plan` previews what `push` would do without touching the network, `push` creates or updates one issue per requirement with a managed body block, and `pull` brings tracker status back into `requirements.csv` under a lifecycle guard. Every command that could write is a dry run unless `--apply` is given.

## Requirements
### Requirement: Tracker selection and configuration
The system SHALL require `--tracker github|jira|ado` and SHALL build a tracker client only when `push` or `pull` has selected rows. GitHub SHALL use the `gh` CLI, adding `--repo` only when given; otherwise `gh` itself resolves `GH_REPO` or the current repository (`GH_REPO` is read only for the displayed target). Jira SHALL need `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_PROJECT`; Azure DevOps SHALL need `ADO_ORG_URL`, `ADO_PROJECT`, `ADO_PAT`. `gh` login is not checked in advance.

#### Scenario: GitHub with an explicit repository
- **WHEN** `push --tracker github --repo o/r` runs with `gh` installed
- **THEN** every `gh issue` invocation ends with `--repo o/r`, and issue bodies are passed on stdin through `--body-file -`

#### Scenario: GitHub without the gh CLI
- **WHEN** `push --tracker github` selects rows and `gh` is not on `PATH`
- **THEN** the command fails with a usage error saying the gh CLI is not installed

#### Scenario: Issue type
- **WHEN** `--issue-type` is not given
- **THEN** Jira issues are created as `Story` and Azure DevOps work items as `User Story`

#### Scenario: Nothing selected needs no configuration
- **WHEN** `push` or `pull` selects no rows
- **THEN** it prints `no requirements selected` and exits 0 without building a tracker client

### Requirement: Configuration and usage errors exit 2 without leaking secrets
The system SHALL treat missing tracker variables, a non-https base URL, unknown requirement IDs, a missing `--schema` file, unreadable registers and other `ValueError`s as usage errors: it SHALL print `error: <message>` to stderr and exit 2. Messages SHALL name missing variables but never print their values. `JIRA_BASE_URL` and `ADO_ORG_URL` MUST be `https://` URLs, except `http://` for `localhost`, `127.0.0.1` or `::1`. The Authorization header SHALL never appear in output.

#### Scenario: Jira variables missing
- **WHEN** `push --tracker jira` runs with only `JIRA_BASE_URL` and `JIRA_API_TOKEN` set
- **THEN** the error names `JIRA_EMAIL, JIRA_PROJECT`, does not contain the token value, and the exit code is 2

#### Scenario: Non-local http Azure DevOps URL
- **WHEN** `ADO_ORG_URL` is `http://dev.example.com`
- **THEN** client construction fails with a usage error requiring an `https://` URL

#### Scenario: Unknown ID
- **WHEN** `plan --tracker github --ids R-404` names an ID that is in no register
- **THEN** the command exits 2 with `unknown requirement ID(s): R-404`

### Requirement: Row selection with --ids and --status
The system SHALL accept `--ids` and `--status` as space-separated lists, also split on commas. For `plan` and `push`, `--ids` SHALL select exactly the named rows and take precedence over `--status`; otherwise rows SHALL be selected whose `Status` matches `--status` case-insensitively, defaulting to `agreed`. For `pull`, both options SHALL act as filters, with every register row a candidate when neither is given. When an ID appears in several register files, the first occurrence SHALL be used.

#### Scenario: Default push selection
- **WHEN** `push --tracker github` runs without `--ids` or `--status`
- **THEN** only rows with `Status` `agreed` are pushed

#### Scenario: Naming a draft row
- **WHEN** `plan --tracker jira --ids R-007` names a `draft` row
- **THEN** that row's action is `create-or-match`

### Requirement: Plan is offline and reports an action per row
The system SHALL make `plan` read only the workspace, never call the tracker or need credentials, and exit 0 unless a usage error occurs. Each row SHALL get one action: `create-or-match` (selected, no reference for this tracker in `Links`), `update` (selected, reference present), `skip` (not selected) or `move-on-board` (withdrawn, rejected or deferred with a reference). Withdrawn, rejected or deferred rows without a reference SHALL be left out.

#### Scenario: Plan never touches the tracker
- **WHEN** `plan --tracker github` runs with a client whose lookup raises if called
- **THEN** the command exits 0 and the client is never called

#### Scenario: Withdrawn row with a reference
- **WHEN** a `withdrawn` row has `Links` `github:o/r#6 RDR-002`
- **THEN** the plan lists it as `move-on-board`, `withdrawn -> (manual)`, with the reason `close o/r#6 by hand with the reason (RDR-002)`

#### Scenario: Expected initial tracker status
- **WHEN** an agreed row is `create-or-match` for GitHub under the default schema
- **THEN** its status reads `agreed -> open`: the first `issues.status_map.github` key without a `:` that maps to `agreed`

#### Scenario: Unselected row
- **WHEN** a `draft` row is not selected
- **THEN** the plan lists it as `skip` with `Status=draft; name it in --ids to push it`

### Requirement: Plan output as table and JSON
Text output SHALL be a header line (tracker, target, command, network, timestamp), a Markdown table `ID | Action | Issue | Title | Status | Notes`, a summary counting each action and a footer. `--format json` SHALL print an object with `command`, `tracker`, `target`, `network`, `generated`, `apply`, `actions` and `summary`, each plan action carrying the managed-block `body`. `--out FILE` SHALL also write the plan JSON to FILE. Plan bodies SHALL always be Markdown, whatever the tracker.

#### Scenario: JSON plan file
- **WHEN** `plan --tracker github --out plan.json` runs
- **THEN** `plan.json` has `command` `plan`, `network` `false`, and the first action carries `id`, `action`, `issue`, `title`, `status`, `tracker_status` and a `body` that starts with the begin marker

#### Scenario: Plan footer
- **WHEN** the plan selects R-001, R-002 and R-005 for pushing
- **THEN** the footer reads ``Nothing has been written. To apply: `push --tracker github --ids R-001,R-002,R-005 --apply`.``

#### Scenario: Text table omits bodies
- **WHEN** `plan` runs with the default text format
- **THEN** the table rows show no body, and the summary line ends with `(push)`

### Requirement: Issue title format
The system SHALL title each issue `<ID>: <label>`, where the label is the row's `Title` collapsed to one line or, if `Title` is empty, the first 80 characters of the whitespace-collapsed `Text` with trailing spaces removed.

#### Scenario: Title from Title
- **WHEN** R-001 has `Title` `Earn points`
- **THEN** the issue title is `R-001: Earn points`

#### Scenario: Title from Text
- **WHEN** R-002 has no `Title` and a `Text` longer than 80 characters
- **THEN** the issue title is `R-002: ` followed by the first 80 characters of the text, with trailing spaces removed

### Requirement: Managed body block
The system SHALL write requirement content into a block delimited by `<!-- re-skills:begin -->` and `<!-- re-skills:end -->`, holding the ID header (type, priority, register status), text, attributes (Source, Rationale, Verification defaulting to `TBD`, Owner if present), acceptance criteria from `stories/*.md`, a trace section and a footer saying edits are overwritten. GitHub bodies SHALL be Markdown, Azure DevOps bodies escaped HTML, and Jira bodies ADF with the markers as visible paragraphs.

#### Scenario: Block content
- **WHEN** R-001 has an acceptance criterion in `stories/earn.md`, source `S-01` in `sources.csv`, `RDR-001` in `Links`, and test and code trace rows
- **THEN** the block lists `R-001.AC1`, `S-01 (Programme T&C draft v3)`, `Decisions and links: RDR-001`, the test and code paths, and no `openspec` path

#### Scenario: Trace limits
- **WHEN** `trace/trace.csv` holds `verified-by`, `implemented-by` and `mentioned-in` rows for a requirement
- **THEN** the block lists up to 10 tests and 10 code paths and leaves out `mentioned-in` rows and tracker references

#### Scenario: HTML escaping
- **WHEN** an Azure DevOps block is rendered for text containing `<script>`
- **THEN** the rendered HTML contains no literal `<script>` tag

### Requirement: Re-sync replaces only the managed block
On `push` to an existing issue, the system SHALL replace only the span between the first begin and end markers and keep everything outside it unchanged. An empty body SHALL become the block. A non-empty body without exactly one begin and one end marker SHALL be left untouched and reported `markers-missing`. An issue whose block text, title and requested labels already match SHALL be reported `unchanged` and not written.

#### Scenario: Human notes kept
- **WHEN** an issue body is `Design notes...`, then a stale block, then `Discussion: keep this.`, and `push --apply` runs
- **THEN** the body still starts with the notes and ends with the discussion, contains exactly one begin marker, and the stale text is gone

#### Scenario: Doubled or absent markers
- **WHEN** a non-empty issue body has no markers, or has two begin markers
- **THEN** push reports `markers-missing`, does not update the issue, and exits 1

#### Scenario: Escaped markers in Azure DevOps
- **WHEN** an Azure DevOps description holds `&lt;!-- re-skills:begin --&gt;` and `&lt;!-- re-skills:end --&gt;` paragraphs between other content
- **THEN** the markers are recognized, only that span is replaced, and the content before and after is kept

### Requirement: Withdrawn, rejected and deferred rows are never pushed
The system SHALL never create or update an issue for a row whose `Status` is `withdrawn`, `rejected` or `deferred`, even when named in `--ids`. If the row has a tracker reference or a matching issue exists, `push` SHALL report `move-on-board` with the reference so that a person can close it; otherwise it SHALL report `skip` with `never pushed`.

#### Scenario: Withdrawn row named explicitly
- **WHEN** `push --apply --ids R-006` names a withdrawn row with an existing issue `R-006: Old idea`
- **THEN** the action is `move-on-board` with issue `github:o/r#6`, no create or update call is made, and the exit code is 1

### Requirement: Matching existing issues and avoiding duplicates
Before creating anything, `push` SHALL look up issues whose title contains the ID as a whole token (not followed by a digit or `.AC`). A single candidate whose title starts with the ID, or a single candidate overall, SHALL be the match. Several candidates otherwise SHALL be reported `ambiguous` and left alone. A `Links` reference for this tracker with no matching issue SHALL be reported `missing-issue`. Only rows with no reference and no match SHALL be created.

#### Scenario: Tracker lookups
- **WHEN** push looks up IDs
- **THEN** GitHub lists up to 1000 issues of any state and searches `"<ID>" in:title` for unfound IDs if that limit is reached, Jira queries `summary ~` within `JIRA_PROJECT`, and Azure DevOps queries `[System.Title] CONTAINS` within the project

#### Scenario: Ambiguous candidates
- **WHEN** issues `Follow-up on R-001 and R-002` and `Question about R-001` exist and R-001 is pushed
- **THEN** the action is `ambiguous`, the reason lists keys `1, 2`, and nothing is created or updated

#### Scenario: Leading title wins
- **WHEN** the candidates are `Follow-up on R-001` and `[R-001] Earn`
- **THEN** `[R-001] Earn` is the match

#### Scenario: Longer ID is not a match
- **WHEN** the only issue is titled `R-0012: other`
- **THEN** R-001 has no match

#### Scenario: Reference without an issue
- **WHEN** R-001 has `github:o/r#41` in `Links` and no issue title holds R-001
- **THEN** push reports `missing-issue` and creates no issue

#### Scenario: Idempotent re-push
- **WHEN** `push --apply` runs twice on the same rows with the same labels
- **THEN** the second run reports every row `unchanged` and creates no new issue

### Requirement: Dry run by default and --apply
The system SHALL make `push` and `pull` dry runs unless `--apply` is given. A dry run SHALL make only read calls to the tracker, write nothing to the registers, and end with `Nothing has been written.` and the command to apply. With `--apply`, `push` SHALL create or update issues, adding `--label` values as GitHub labels (which must already exist), Jira labels or Azure DevOps tags. `pull --apply` SHALL write the register but never the tracker.

#### Scenario: Dry-run push
- **WHEN** `push --tracker github` runs without `--apply` for three new agreed rows
- **THEN** the summary shows `3 create`, the footer says nothing has been written, and the client receives only lookup calls

#### Scenario: Applied push
- **WHEN** the same push runs with `--apply --label requirement`
- **THEN** the summary shows `3 created` and the first issue carries the label `requirement`

### Requirement: Recording tracker references in Links
With `--apply`, `push` SHALL append the reference of every `created`, `updated` or `unchanged` issue to the row's `Links` in `requirements.csv` when not already present, adding the `Links` column if missing. References SHALL be `github:<owner>/<repo>#<n>` (from the issue URL, else `--repo`), `jira:<KEY>` or `ado:<id>`. Rows in other register files and rows whose create or update failed SHALL get no reference.

#### Scenario: References after create
- **WHEN** `push --apply` creates issues 1 and 2 for R-001 (`Links` `RDR-001`) and R-002 (empty `Links`)
- **THEN** `Links` becomes `RDR-001 github:o/r#1` and `github:o/r#2`, and the footer reports the references now held

#### Scenario: Partial Jira failure
- **WHEN** the third Jira create returns HTTP 500
- **THEN** that row is reported `error` with `HTTP 500: boom`, the two created rows get `jira:LOY-1` and `jira:LOY-2`, the failed row's `Links` stays empty, and the token never appears in the output

### Requirement: Status mapping through schema issues.status_map
The system SHALL map a tracker status to a requirement status through `schema.json` `issues.status_map.<tracker>`, matching keys case-insensitively. A GitHub issue closed as `NOT_PLANNED` SHALL use key `closed:not_planned`, defaulting to `rejected` and never falling back to `closed`; other closed GitHub issues SHALL try `closed:completed`, then `closed`. A status with no mapping SHALL be reported `unmapped`, naming the key and `issues.status_map.<tracker>`.

#### Scenario: Default map
- **WHEN** the schema does not override `issues.status_map`
- **THEN** GitHub `open`/`closed` map to `agreed`/`implemented`; Jira `To Do` and `In Progress` to `agreed` and `Done` to `implemented`; Azure DevOps `New` and `Active` to `agreed`, `Resolved` to `implemented` and `Closed` to `verified`

#### Scenario: Not planned overridden by schema
- **WHEN** the schema maps github `closed:not_planned` to `deferred` and an agreed row's issue is closed as not planned
- **THEN** `pull --apply` sets the row to `deferred` and exits 0

#### Scenario: Case-insensitive key
- **WHEN** the schema maps jira `done` to `implemented` and the issue status is `DONE`
- **THEN** pull maps it to `implemented`

#### Scenario: Unmapped status
- **WHEN** a Jira issue is `In Review` and the map has no such key
- **THEN** pull reports `unmapped` with `'In Review' is not in issues.status_map.jira` and exits 1

### Requirement: Pull lifecycle guard
`pull` SHALL consider each candidate row with a title-matched issue, whether or not `Links` holds a reference, and omit rows with neither. It SHALL write only the `Status` cell, only for class `update` (a move listed in `schema.lifecycle.transitions`), and only in `requirements.csv` (other files: `skip`). Withdrawn, rejected and deferred rows SHALL never be overwritten. The contract's "never sets `agreed`" holds only for draft or proposed rows: implemented to agreed is written.

#### Scenario: Guard order
- **WHEN** pull classifies a row
- **THEN** it checks, in order: `unmapped`; for a withdrawn, rejected or deferred row, `unchanged` or else `conflict-lifecycle`; `unchanged`; `needs-person` (target `agreed` from draft or proposed); `needs-evidence`; `update`; `skip-coarse-map` (a backward move along draft, proposed, agreed, implemented, verified); otherwise `conflict`

#### Scenario: Guard classes for GitHub
- **WHEN** pull runs on agreed→closed-completed, agreed→open, verified→closed, implemented→open, agreed→closed-not-planned, withdrawn→open, draft→closed and proposed→open
- **THEN** the classes are `update`, `unchanged`, `skip-coarse-map`, `update`, `conflict` (mapped `rejected`), `conflict-lifecycle`, `conflict` and `needs-person`, the dry run leaves the file byte-identical, and `--apply` changes only R-001 to `implemented` and R-004 to `agreed`

#### Scenario: Verified needs evidence
- **WHEN** an implemented row's Azure DevOps item is `Closed` (mapped `verified`), with no `verified-by` test in `trace/trace.csv` and no `test`, `inspection`, `demonstration` or `review` substring in `Links`
- **THEN** pull reports `needs-evidence`; after a `verified-by` row is added to `trace/trace.csv`, `pull --apply` sets it to `verified`

#### Scenario: Skipped lifecycle step
- **WHEN** an agreed row's Azure DevOps item is `Closed` (mapped `verified`)
- **THEN** pull reports `conflict`, because agreed to verified is not a transition

### Requirement: Finding kinds and exit codes
The system SHALL exit 0 when nothing needs reporting, 1 on a finding or a failed tracker call, and 2 on a usage or configuration error. `push` findings SHALL be `ambiguous`, `markers-missing`, `missing-issue`, `move-on-board` and `error`. `pull` findings SHALL be `ambiguous`, `needs-person`, `needs-evidence`, `skip-coarse-map`, `conflict`, `conflict-lifecycle`, `unmapped` and `missing-issue`. A failed create or update SHALL become that row's `error` while other rows continue.

#### Scenario: Clean push
- **WHEN** every selected row is created, updated, unchanged or skipped
- **THEN** the exit code is 0

#### Scenario: Failed lookup
- **WHEN** the tracker lookup call fails
- **THEN** the command prints `error: <message>` to stderr and exits 1 before reporting any action

#### Scenario: Findings in pull
- **WHEN** any pulled row is classed `needs-person` or `conflict`
- **THEN** the exit code is 1 and the register is not written for that row

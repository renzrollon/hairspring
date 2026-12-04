# traceability Specification

## Purpose
`re-lint trace` (source `packages/re-lint/src/re_lint/tracing.py`, vendored as `scripts/trace_matrix.py` into the `traceability-matrix` and `change-impact` skills) links requirement IDs to their sources, decisions, code, tests and commits. `build` scans the workspace registers, the repository files and git history and writes `trace.csv`, `trace.md` and `gaps.json`. `impact` follows those links from given IDs, and `gaps` recomputes coverage gaps from a built `trace.csv` and the current register, with an optional failing exit code for CI.

## Requirements
### Requirement: Workspace, schema and repository resolution
The system SHALL resolve the workspace from `--workspace` when given. Otherwise it SHALL walk up from `--repo` (or the current directory) to the nearest folder holding `.git`, falling back to the nearest folder holding `requirements/`, and use the schema's `workspace` value (default `requirements`) under that root. The system SHALL load `--schema` when given, else `<workspace>/schema.json`, merged over the built-in defaults. `--workspace` and `--schema` SHALL be accepted by `build`, `impact` and `gaps`. `--repo` SHALL be accepted only by `build`. Without `--repo`, `build` SHALL scan the repository root found from the workspace. `gaps` SHALL always derive its repository root from the workspace, so the file paths it reports for register rows are relative to that root even when `build` ran with a different `--repo`. The code does not reconcile that difference, and whether it is intended is undetermined.

#### Scenario: Missing schema file
- **WHEN** `--schema` names a file that does not exist
- **THEN** the command prints `error: schema file not found: <path>` to stderr and exits 2

#### Scenario: Malformed schema
- **WHEN** the schema file is not valid JSON
- **THEN** the command prints an `error:` line to stderr and exits 2

#### Scenario: Repo is not a folder
- **WHEN** `build --repo DIR` names a path that is not a directory
- **THEN** the command exits 2 with `--repo <path> is not a folder`

### Requirement: Requirement register input
`build` SHALL read requirement rows from `<workspace>/requirements.csv` and `<workspace>/stories/*.md` (tables with an `ID` column whose values match the schema's requirement ID pattern). When an ID occurs more than once, the first occurrence SHALL win, with `requirements.csv` read before the stories. When no requirement rows are found, `build` MUST fail with a usage error. A register that is not valid UTF-8 MUST also fail with a usage error.

#### Scenario: Empty register
- **WHEN** `re-lint trace build` runs in a workspace with no requirement rows
- **THEN** it exits 2 and stderr contains `no requirements found`

### Requirement: Links from the registers and sources.csv
For each requirement row, `build` SHALL add `derives-from` links to every source, stakeholder or interview ID in the `Source` column. When the `Source` column holds no such ID and is not empty-like (empty, `TBD`, `TBC`, `?`, `??`, `n/a`, `-`), it SHALL add one `derives-from` link whose `To` is the whitespace-normalized cell text. Each `Links` token (split on whitespace, commas and semicolons) SHALL be treated as follows:
- tokens containing `://` SHALL be ignored;
- a token that is exactly a decision ID SHALL become a `decided-by` link;
- a token with neither `/` nor `.` SHALL be ignored by `build` (for example another requirement ID or a change ID);
- any other token SHALL be treated as a repo path, with the `#fragment` and leading `./` removed. It SHALL become a decision, test or code link when it falls in a decision folder or matches the test or code globs, checked in that order, and SHALL be ignored otherwise.

When `<workspace>/sources.csv` exists, every row with a valid source ID SHALL add a `derives-from` link from each canonical requirement ID cited in any of its other columns. If `sources.csv` cannot be read, the system SHALL skip it silently. The evidence for register-derived links SHALL be the register `file:line`.

#### Scenario: Source ID and decision link
- **WHEN** `R-001` has `Source` `S-01` and `Links` `RDR-001`
- **THEN** `trace.csv` holds `R-001,requirement,S-01,source,derives-from,requirements/requirements.csv:<line>` and an `R-001 -> RDR-001` `decided-by` row

#### Scenario: Linked ADR path
- **WHEN** `R-041` has `Links` `docs/adr/0001-minimum.md`
- **THEN** `trace.csv` holds `R-041 -> docs/adr/0001-minimum.md` with relation `decided-by`

### Requirement: Decision records and ADR folders
`build` SHALL treat files ending in `.md`, `.markdown`, `.adoc`, `.rst` or `.txt` under `<workspace>/decisions/` or under any folder in `schema.trace.adr_dirs` as decision records. The default `adr_dirs` are `docs/adr`, `doc/adr`, `adr` and `docs/decisions`. Where `docs/tooling-contract.md` lists three folders, the code's four win. When the file name starts with a decision ID, `To` SHALL be that ID; otherwise it SHALL be the repo-relative path. When a record has Requirements Decision Record markers, IDs on those lines and in those sections SHALL produce `decided-by` links, and IDs elsewhere in the file SHALL produce `mentioned-in` links with `ToType` `decision`. The markers are an `Affected requirements:` or `Requirements affected:` bullet, or a heading starting `Requirement Updates`, `Affected requirements` or `Decision Outcome`. When a record has none of these markers, every canonical ID in it SHALL produce a `decided-by` link.

#### Scenario: RDR scoping
- **WHEN** `decisions/RDR-001-expiry.md` lists `- Affected requirements: R-001`, cites `R-002` under `### Constraints` and `R-003` under `## Requirement Updates`
- **THEN** `R-001` and `R-003` get `decided-by` `RDR-001`, and `R-002` gets `mentioned-in` `RDR-001` and no `decided-by` link

#### Scenario: Plain ADR
- **WHEN** `docs/adr/0001-plain.md` has no RDR markers and says `Applies to R-002.`
- **THEN** `R-002` gets `decided-by` `docs/adr/0001-plain.md`

### Requirement: Code and test file scanning
`build` SHALL list candidate files with `git ls-files --cached --others --exclude-standard`. When git is missing or the command fails, it SHALL walk the tree instead, skipping symlinked folders and folders holding `pyvenv.cfg`. In both modes it SHALL skip paths inside well-known tool, dependency and build folders (for example `.git`, `node_modules`, `vendor`, `.venv`, `__pycache__`, `build`, `dist`, `target`, `*.egg-info`). Each file SHALL be classified in this order:
- a decision record;
- skipped, when it lies under the workspace folder (unless the workspace is the repo root);
- an OpenSpec file, when its path starts with `openspec/`;
- a test, when it matches the test globs;
- code, when it matches the code globs.

The globs SHALL come from `schema.trace.code_globs` and `schema.trace.test_globs`. Default code globs: `src/**`, `app/**`, `lib/**`, `pkg/**`, `internal/**`, `cmd/**`, `services/**`. Default test globs: `tests/**`, `test/**`, `spec/**`, `**/*_test.*`, `**/*.test.*`, `**/*.spec.*`, `**/test_*.py`, `e2e/**`. `--code-glob` and `--test-glob` SHALL replace the schema lists rather than extend them. In a glob, `**` spans folders, a pattern without `/` matches the file name at any depth, and a trailing `/` matches everything beneath it. Files that are symlinks, larger than `--max-bytes` (default 1,000,000), have a binary suffix, or contain a NUL byte in their first 8 KB SHALL be skipped. Code files SHALL yield `implemented-by` links from canonical IDs (for example `R-012` or `R-012.AC2`), with `file:line` evidence.

#### Scenario: Code glob replacement
- **WHEN** `build --code-glob lib/** --test-glob tests/**` runs and the only code citing `R-001` is `src/loyalty/earn.py`
- **THEN** no `R-001 -> src/loyalty/earn.py` row is written

#### Scenario: Ignored and binary files
- **WHEN** `R-001` appears in `node_modules/pkg/index.js`, `src/loyalty/blob.bin` and a file with NUL bytes
- **THEN** none of those paths appear in `trace.csv`

#### Scenario: Oversized file and virtualenv without git
- **WHEN** `build --no-git --max-bytes 100` runs outside a git repository, `src/huge.py` exceeds 100 bytes and `tools/env/` holds `pyvenv.cfg`
- **THEN** neither file is traced while `src/app.py` yields an `implemented-by` link

### Requirement: Test-name ID forms
In test files, `build` SHALL accept canonical IDs. Unless `schema.trace.test_name_forms` is `false`, it SHALL also accept these test-name forms, normalized to the canonical form with the schema's prefix and digit count:
- snake forms `r_012`, `r012`, `R012`, each optionally followed by `_ac2` or `ac2`;
- camel forms `R012` or `R012AC2` inside an identifier.

Both forms SHALL count when they appear inside an identifier starting with `test` (case-insensitive). The camel form SHALL count only there. Outside such identifiers, only the upper-case, underscore-free marker spelling (for example `@pytest.mark.R041`) SHALL count, and only for IDs present in the register. Test-name numbers SHALL be between the schema's digit count and two more. A test link's `To` SHALL be `path::test name` when a declaration is found on the citing line, on the `def`/`func` line just above, or within three lines below across only blank, comment, annotation or attribute lines. It SHALL be the bare path otherwise. The declarations recognized are Python `def test*`, Go `func Test*`, JS-style `it`/`test`/`describe`/`context`/`specify`/`scenario` string names, JUnit `@DisplayName`, and `void`/`Task`/`fun` methods.

#### Scenario: Snake-case test name
- **WHEN** `tests/test_earn.py` defines `def test_r_001_credits_one_point_per_dollar():`
- **THEN** `trace.csv` holds `R-001 -> tests/test_earn.py::test_r_001_credits_one_point_per_dollar` with `verified-by` and `ToType` `test`

#### Scenario: Fixture string is not a citation
- **WHEN** a test body contains `data = "r080"`
- **THEN** no `verified-by` link to `R-080` is created

#### Scenario: Forms disabled
- **WHEN** the schema sets `"trace": {"test_name_forms": false}`
- **THEN** `def test_r_012_x():` yields no reference, and a canonical `R-012` on the same line still counts

### Requirement: OpenSpec files as mentions
`build` SHALL scan every readable file under `openspec/`, regardless of the code and test globs, for canonical IDs. Each one SHALL be recorded as a `mentioned-in` link with `ToType` `code` and `file:line` evidence. Such mentions MUST NOT count as an implementation reference, MUST NOT count toward `with_code_or_commit`, MUST NOT produce `code-cites-unknown-id` or `code-cites-retired-id` gaps, and SHALL be excluded from the Mermaid graph.

#### Scenario: Spec cites an agreed requirement
- **WHEN** `openspec/changes/add-redemption/specs/redemption/spec.md` cites `R-041` on line 1 and no code cites it
- **THEN** `trace.csv` holds `R-041 -> <spec path>` `mentioned-in` with evidence `<spec path>:1`, no `implemented-by` row for it, and `R-041` is reported as `agreed-without-implementation`

#### Scenario: Spec cites a withdrawn requirement
- **WHEN** an OpenSpec file cites withdrawn `R-019`
- **THEN** no retired-ID gap is produced from that file

### Requirement: Git log scanning
When `schema.trace.scan_git_log` is true (the default) and `--no-git` is not given, `build` SHALL read up to `--max-commits` (default 10,000) commit subjects and bodies. Each canonical ID found SHALL add a `mentioned-in` link with `ToType` `commit`, where both `To` and `Evidence` are the short hash. `--since` SHALL be passed to git as `--since=<value>` when the value starts with `YYYY-MM-DD`, and as the range `<value>..HEAD` otherwise. When git fails and the folder is a git repository with `--since` set, `build` MUST exit 2 (unknown revision). Otherwise a git failure or a non-git folder SHALL skip the log silently. Commit links MUST NOT produce any gap.

#### Scenario: Commit citing IDs
- **WHEN** a commit message is `feat(earn): credit points (R-001, R-002)`
- **THEN** `trace.csv` holds `mentioned-in` rows from `R-001` and `R-002` to that commit's short hash

#### Scenario: Since a revision
- **WHEN** `build --since HEAD~1 --format json` runs
- **THEN** it exits 0 and `scanned.commits_scanned` is 1

#### Scenario: Unknown revision
- **WHEN** `build --since no-such-rev` runs in a git repository
- **THEN** it exits 2

#### Scenario: Unknown ID in a commit
- **WHEN** a commit message cites `R-777`, which is not in the register
- **THEN** no gap mentions `R-777`

### Requirement: trace.csv output
`build` SHALL write `trace.csv` with the columns `From,FromType,To,ToType,Relation,Evidence`. `FromType` SHALL always be `requirement`. `From` SHALL keep an acceptance-criterion suffix such as `R-012.AC2` when cited. `ToType` SHALL be one of `source`, `decision`, `code`, `test`, `commit`, and `Relation` one of `derives-from`, `decided-by`, `implemented-by`, `verified-by`, `mentioned-in`. The file SHALL hold one row per distinct (`From`, `To`, `Relation`), keeping the first evidence found. Rows SHALL be sorted by `From` (numeric-aware), then `To`, then `Relation`. The file SHALL contain no timestamps, so rebuilding unchanged input yields byte-identical `trace.csv` and `gaps.json`. The output folder SHALL be `--out` when given, else `<workspace>/trace`, and SHALL be created when missing.

#### Scenario: Default output
- **WHEN** `re-lint trace build` runs with no `--out`
- **THEN** `<workspace>/trace/` contains exactly `trace.csv`, `trace.md` and `gaps.json`, and the first line of `trace.csv` is the column header

#### Scenario: Deterministic rebuild
- **WHEN** `build` runs twice on unchanged input
- **THEN** `trace.csv` and `gaps.json` are byte-identical between runs

### Requirement: Gap kinds
The system SHALL compute gaps from the trace links and the current register. Requirement-level gaps SHALL skip rows whose status is `withdrawn` or `rejected`. The kinds are:
- `requirement-without-test`: status in the committed set (default `agreed`, `implemented`, `verified`), no test link, and `Verification` not `inspection`, `analysis` or `demonstration`. Any other `Verification` value triggers this gap, not only an empty value or `test` as the module docstring says.
- `requirement-without-source`: `Source` is empty-like and there is no source link, or `Source` cites `S-`/`SH-` IDs missing from `sources.csv`/`stakeholders.md`, checked only when that register file exists. By default this applies to every non-retired status.
- `agreed-without-implementation`: status in the committed set and no code or commit link, where OpenSpec mentions do not count.
- `test-cites-unknown-id`, `code-cites-unknown-id`: a non-mention test or code link whose base ID is not in the register.
- `test-cites-retired-id`, `code-cites-retired-id`: a non-mention test or code link whose base ID is withdrawn or rejected.

Citation gaps SHALL be deduplicated per (ID, evidence) and take `file` and `line` from the evidence. Gaps SHALL be ordered by kind (in the order above), then ID, then file, then line. Requirements that are not committed and have no test SHALL be counted in `uncommitted_without_test` and not reported as gaps. `mentioned-in` rows with `ToType` `decision` count toward `with_decision` like `decided-by` rows. Whether that counting is intended is undetermined.

#### Scenario: Status-aware gaps on the sample fixture
- **WHEN** the fixture register has implemented `R-002` with no test, draft `R-080` citing unregistered `S-19`, agreed `R-041` with no code, withdrawn `R-019` cited by code, and a test named for unknown `R-999`
- **THEN** `gaps.json` lists exactly `requirement-without-test` R-002, `requirement-without-source` R-080, `agreed-without-implementation` R-041, `test-cites-unknown-id` R-999 and `code-cites-retired-id` R-019 (at `src/loyalty/earn.py` line 3)

### Requirement: gaps.json and build summary output
`build` SHALL write `gaps.json` as `{"summary": {...}, "gaps": [...]}`, indented by 2. `summary` SHALL hold these keys:
- `requirements`, `in_scope`, `retired`;
- `with_source`, `with_decision`, `with_code_or_commit`, `with_test`;
- `uncommitted_without_test`, `without_tests`, `without_source`;
- `tests_citing_unknown_or_retired`, `code_citing_unknown_or_retired`;
- `agreed_without_implementation`, `links`.

Every gap SHALL carry `kind`, `id`, `file`, `line` and `detail`. Requirement-level gaps SHALL add `status` and `text` (the Title or Text). Citation gaps SHALL add `target`, and retired-citation gaps SHALL also add `status`. With `--format text` (the default), `build` SHALL print a short summary ending in `wrote <paths>`. With `--format json`, it SHALL print `{"summary", "scanned", "outputs"}`, where `scanned` holds `files_scanned`, `files_skipped`, `commits_scanned` and `git_log`.

#### Scenario: Gap entry fields
- **WHEN** `build` completes on a workspace with gaps
- **THEN** every entry in `gaps.json` has at least the keys `kind`, `id`, `file`, `line`, `detail`

#### Scenario: Text summary
- **WHEN** `build` runs on a register of 5 requirements
- **THEN** stdout contains `trace: 5 requirements`

### Requirement: trace.md report
`build` SHALL write `trace.md` with these parts:
- a `# Trace matrix` header table: Generated date, short HEAD commit or `not a git repository`, the reconstructed command, requirement files read, and the code and test globs;
- a `## Coverage summary` table;
- a `## Graph` section with a Mermaid `graph LR` block;
- a `## Gaps` section with one `###` table per group: requirements without tests, requirements without a source, tests citing unknown or retired IDs, code citing unknown or retired IDs, and agreed or later requirements without an implementation reference. An empty group SHALL show `None.`;
- a `## Matrix` table with the columns Requirement, Status, Sources, Decisions, Code, Tests, Commits and Specs. It SHALL list up to 5 items per cell plus `+N more`, and include IDs traced but not in the register as `not in register`;
- a `## Commits citing requirement IDs` table, listing up to 50 commits, when any commit cites an ID.

The Mermaid graph SHALL exclude commit and `mentioned-in` rows, and SHALL group test links per file. Source edges SHALL point from the source to the requirement. Requirement nodes with requirement-level gaps, or not in the register, SHALL get class `gap`, and withdrawn or rejected ones class `retired`. The graph SHALL draw at most `--max-graph-edges` links (default 80). When it is truncated, a note `Graph truncated: <shown> of <total> links drawn` SHALL follow. When there are no links, the report SHALL say `No links to draw yet.`.

#### Scenario: Truncated graph
- **WHEN** `build --max-graph-edges 3` runs on a trace with more than 3 drawable links
- **THEN** `trace.md` contains a fenced `mermaid` block starting `graph LR` and the text `Graph truncated: 3 of`

#### Scenario: Retired node and no commits
- **WHEN** `build` runs with the default edge limit on a trace where withdrawn `R-019` is cited by code
- **THEN** the graph has `class R019 retired`, no truncation note, and no commit nodes

### Requirement: impact command
`impact ID [ID ...]` SHALL read the trace from `--trace` (default `<workspace>/trace/trace.csv`) and the current register. Hand-built rows SHALL be normalized:
- rows pointing to a requirement are reversed, and `source-of` becomes `derives-from`;
- the types `adr`/`change` become `decision`, and `stakeholder`/`interview` become `source`;
- a `git:` prefix on commit targets is dropped;
- requirement-to-requirement rows become bidirectional links.

IDs SHALL be accepted in canonical form, with an acceptance-criterion suffix (which is stripped), in test-name forms such as `r_041`, or as comma lists. Starting from the seeds, `impact` SHALL follow links breadth-first up to `--depth` hops (1, 2 or 3, default 2). Requirement IDs in the `Links` column SHALL be followed in both directions. A requirement SHALL reach its artifacts, and decisions, code and tests SHALL reach the other requirements that share them. Sources, commits and OpenSpec mentions SHALL be reported but not followed. The output SHALL list each requirement's hop, how it was reached, status and title, plus groups for decisions, code, tests, sources, commits and mentions. It SHALL be printed as text (default), JSON (`seeds`, `depth`, `requirements`, `decisions`, `code`, `tests`, `sources`, `commits`, `mentions`) or Markdown (`## Impact of ...` with one table per group, `None.` when a group is empty). A seed that is neither in the register nor in the trace SHALL produce a stderr warning. When every seed is unknown, when an argument is not a requirement ID, or when the trace file is missing or lacks the required columns, `impact` MUST exit 2.

#### Scenario: Depth 1 versus 2
- **WHEN** `R-002` links to `R-001` in its `Links` column, shares decision `RDR-001`, and only `R-001` is implemented by `src/loyalty/earn.py`
- **THEN** `impact R-002 --depth 1 --format json` returns requirements `R-002` (hop 0) and `R-001` (hop 1), decision `RDR-001` and no code, and the default depth 2 also returns `src/loyalty/earn.py` at hop 2 via `R-001`

#### Scenario: Sources are not followed
- **WHEN** `impact R-041 --depth 3` runs and `R-041` shares only source `SH-01` with other requirements
- **THEN** the only requirement returned is `R-041`

#### Scenario: Markdown with mentions
- **WHEN** `impact r_041 --format md` runs and an OpenSpec file mentions `R-041`
- **THEN** the output starts with `## Impact of R-041` and contains `### Mentions (OpenSpec and spec hand-offs)` listing that file, while the JSON `code` group stays empty

#### Scenario: Hand-built trace rows
- **WHEN** a hand-built `trace.csv` has `S-01,source,R-041,requirement,source-of,...`, an `R-041 -> R-042` `requirement` row and an `adr`-typed row to `docs/adr/0002-x.md`
- **THEN** `impact R-041 --format json` lists source `S-01`, decision `docs/adr/0002-x.md` and requirements `R-041` and `R-042`

#### Scenario: Unknown or invalid seed
- **WHEN** `impact R-500` (unknown) or `impact nonsense` runs
- **THEN** it exits 2

### Requirement: gaps command and CI exit code
`gaps` SHALL read the trace from `--trace` (default `<workspace>/trace/trace.csv`) and recompute gaps against the current register. When the file is missing, it MUST exit 2 with a hint to run `re-lint trace build` first. `--only KIND ...` SHALL restrict output to the named gap kinds, and an unknown kind MUST exit 2. With `--status S ...`, the statuses SHALL replace the committed set for `requirement-without-test` and `agreed-without-implementation`, and `requirement-without-source` SHALL apply only to those statuses. The output formats SHALL be:
- `text` (default): gaps grouped by kind, then `<n> gap(s) (<trace path>)`;
- `json`: `{"summary", "gaps"}`, where `summary` is computed before the `--only` filter;
- `github`: one `::warning` (or `::error` with `--fail-on-gaps`) workflow command per gap, with `file`, `line` when non-zero, and `title=<kind>`, followed by `trace gaps: <n>`.

The command SHALL exit 1 when `--fail-on-gaps` is set and at least one reported gap remains after filtering, and 0 otherwise. The repository CI runs `build --repo examples/loyalty-points --workspace examples/loyalty-points/requirements --no-git --out "$RUNNER_TEMP/trace"` and then `gaps` on that trace without `--fail-on-gaps`, so sample-project gaps are reported but do not fail CI.

#### Scenario: Exit codes
- **WHEN** `gaps` runs on a trace with 5 gaps
- **THEN** it exits 0, and with `--fail-on-gaps` it exits 1 and prints `5 gap(s)`

#### Scenario: GitHub annotations
- **WHEN** `gaps --format github --fail-on-gaps` runs and withdrawn `R-019` is cited at `src/loyalty/earn.py:3`
- **THEN** stdout contains `::error file=src/loyalty/earn.py,line=3,title=code-cites-retired-id::R-019: R-019 is withdrawn`, and without `--fail-on-gaps` the lines start with `::warning `

#### Scenario: Status override for sources
- **WHEN** `gaps --status draft --only requirement-without-source --format json` runs
- **THEN** only the draft requirement with an unregistered source (`R-080`) is reported

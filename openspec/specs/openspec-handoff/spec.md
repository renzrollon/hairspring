# openspec-handoff Specification

## Purpose
`re-lint openspec CHANGE_NAME` (vendored unchanged as `skills/integration/to-openspec/scripts/to_openspec.py`) hands agreed requirements from the requirement register to coding agents. It writes either an OpenSpec change folder, a spec-kit `spec.md` or an Interlock explore brief, and keeps every requirement ID as a trace anchor. A gate refuses the whole hand-off when a selected row is not ready, unless the user passes an explicit override or leaves blocked rows out.

## Requirements
### Requirement: Argument validation and usage errors
The system SHALL exit with code 2, print an `error:` message on stderr, and write nothing for any of these: a CHANGE_NAME that is not kebab-case; a `--capability` value that is not a kebab-case path (segments may be joined by `/`); a `--date` that does not match `YYYY-MM-DD`; an `--ids` value naming an unknown ID; a workspace with no requirements; registers that are not valid UTF-8; or a missing `--schema` file. Passing both `--ids` and `--status` SHALL also exit with code 2.

#### Scenario: Change name not in kebab-case
- **WHEN** the user runs `re-lint openspec "Add Voucher"`
- **THEN** the command exits with code 2 and writes nothing; the message suggests a slugified name

#### Scenario: Unknown requirement ID
- **WHEN** the user runs `re-lint openspec add-x --ids R-404` and no register row has ID `R-404`
- **THEN** the command exits with code 2 and reports `unknown requirement ID(s): R-404`

#### Scenario: Malformed date or capability
- **WHEN** the user passes `--date 03/11/2026` or `--capability "Bad Cap"`
- **THEN** the command exits with code 2

#### Scenario: Date shape only
- **WHEN** the user passes a date with the right shape but no real calendar day, such as `2026-13-45`
- **THEN** the date is accepted and written as given, because only the pattern is checked; no test covers this

### Requirement: Requirement selection
The system SHALL select exactly the IDs named with `--ids`, or otherwise every row whose Status matches one of the `--status` values, compared case-insensitively. `--status` defaults to `agreed`. When an ID appears more than once across the registers, the system SHALL use the first row read.

#### Scenario: Default selection is agreed rows
- **WHEN** the user runs the command with neither `--ids` nor `--status`
- **THEN** only rows with Status `agreed` are considered for hand-off, and draft or proposed rows are neither handed off nor listed

#### Scenario: Explicit IDs in mixed list forms
- **WHEN** the user passes `--ids R-019 R-060 R-043` or `--ids R-040,R-041,R-042`
- **THEN** exactly those rows are considered, whatever their Status; commas, whitespace and repeated arguments are all accepted as separators

### Requirement: Rows that never go across
The system SHALL never hand off a row whose Status is `withdrawn`, `rejected` or `deferred`, or whose Priority is `wont`. When such a row was named with `--ids`, the system SHALL list it under "Not in this change". When `--status` picked it, the system SHALL drop it without listing it.

#### Scenario: Named withdrawn and wont rows are listed
- **WHEN** the user names a withdrawn row `R-019` and a `Priority=wont` row `R-060` with `--ids`
- **THEN** the proposal's "Not in this change" table has `| R-019 | Status=withdrawn |` and `| R-060 | Priority=wont |`, each followed by `; links: <Links>` when the row has Links, and neither row appears in a spec delta

#### Scenario: Only never-selectable rows named
- **WHEN** the user runs `--ids R-019` and `R-019` is withdrawn
- **THEN** the command exits with code 1, prints `nothing to hand off` on stderr, and writes nothing

### Requirement: Hand-off gate blocks unready rows
The system SHALL block a selected row that has any of these findings: `open-tbd` (check `G2`), `not-agreed` (check `selection`), or `no-scenario-source` (check `G4`). Without `--skip-blocked`, a blocked row SHALL make the command print a findings table (ID, Check, Finding, Action) to stdout, exit with code 1, and write no files. The labels `G2` and `G4` refer to a gate numbering that this module does not define.

#### Scenario: TBD in an acceptance criterion blocks the run
- **WHEN** agreed row `R-044` has an acceptance criterion `R-044.AC1` that contains `TBD`, and the user runs with the default selection
- **THEN** stdout contains `| R-044 | G2 | open-tbd in R-044.AC1 |`, the command exits with code 1, and the change folder is not created

#### Scenario: Placeholder tokens that count as open
- **WHEN** any attribute other than ID, or any acceptance criterion of the row, contains `TBD` or `TBC` (whole word, any case), `??`, or `XXX`
- **THEN** the row gets an `open-tbd` finding that names the columns or criterion IDs where the token appears

#### Scenario: Draft row blocks the run
- **WHEN** the user names draft row `R-043` with `--ids`, or a selected row has Status `proposed`
- **THEN** the table reports `not-agreed (Status=<status>)`, the Action column names `--allow-draft`, and the command exits with code 1

#### Scenario: Functional row with nothing to build a scenario from
- **WHEN** a functional row (Type `F`, empty, or any type other than `Q` or `C`) has no acceptance criterion, and its text has no WHEN/IF/WHILE/WHERE clause before the obligation word
- **THEN** the table reports `G4` with `no-scenario-source`, and no flag overrides this finding

### Requirement: Approved overrides
The system SHALL let `--allow-tbd` pass rows blocked only by `open-tbd`, and `--allow-draft` pass rows blocked only by `not-agreed`. Neither flag SHALL lift `no-scenario-source`. A row that goes across through an override SHALL be marked `<Status>; exception: <finding>` in the Traceability table and reported on an `exception:` line on stdout. It SHALL NOT be listed under "Not in this change".

#### Scenario: TBD allowed for an approved ID
- **WHEN** the user runs `--ids R-044 --allow-tbd`
- **THEN** the command exits with code 0, the Traceability row reads `| R-044 | F | must | agreed; exception: open-tbd |`, and "Not in this change" reads `None.`

#### Scenario: Draft allowed for an approved ID
- **WHEN** the user runs `--ids R-043 --allow-draft` and `R-043` is draft
- **THEN** the Traceability row reads `draft; exception: not-agreed`, and stdout contains `exception: R-043: not-agreed`

#### Scenario: Exception printed for a row that is still left out
- **WHEN** `--allow-tbd` clears a row's `open-tbd` finding, but the row is still blocked by another finding and is left out with `--skip-blocked`
- **THEN** stdout still prints an `exception:` line for that row; this looks unintended and no test covers it

### Requirement: Skip blocked rows
With `--skip-blocked`, the system SHALL hand off the rows that pass the gate and list each blocked row under "Not in this change" with its findings. Blocked rows SHALL be listed before never-selectable named rows. When no row is left to hand off, the system SHALL refuse with exit code 1 and the message `nothing to hand off for ...`, followed by the reasons.

#### Scenario: Blocked row left out
- **WHEN** the default selection includes blocked row `R-044` and the user passes `--skip-blocked`
- **THEN** the command exits with code 0, stdout shows `handed off: R-040, R-041, R-042, R-085, R-100`, and the proposal contains `| R-044 | open-tbd in R-044.AC1 |`; draft rows that `--status` never picked are not listed

#### Scenario: Every selected row blocked
- **WHEN** the user runs `--ids R-045 --allow-draft --skip-blocked` and `R-045` is blocked by `no-scenario-source`
- **THEN** the command exits with code 1 and writes nothing

### Requirement: Capability resolution
The system SHALL assign each functional row that goes across to a capability. The first source that applies SHALL win: the `--capability` value; the row's first `cap:<name>` tag; the change name with a leading `add-`, `update-`, `change-`, `remove-` or `fix-` removed; or the whole change name. An ID already anchored in `openspec/specs/` SHALL keep its existing capability, even when `--capability` is given. Quality and constraint rows get no capability.

#### Scenario: Tag and change-name fallback
- **WHEN** the change is `add-voucher-redemption`, `R-041` has the tag `cap:checkout`, and `R-040` has no cap tag
- **THEN** `R-041` lands in `specs/checkout/spec.md` and `R-040` lands in `specs/voucher-redemption/spec.md`

#### Scenario: Tag parsing
- **WHEN** the Tags attribute holds several tokens separated by whitespace, commas or semicolons, and one of them is `cap:<name>`
- **THEN** the name is lower-cased and used as is when it is a kebab-case path, and is slugified when it is not

#### Scenario: Existing spec keeps its capability over the option
- **WHEN** `openspec/specs/checkout/spec.md` already has a requirement for `R-041`, and the user runs `update-redemption --ids R-040,R-041 --capability redemption`
- **THEN** `R-040` lands in `specs/redemption/spec.md`, `R-041` lands in `specs/checkout/spec.md`, and stdout warns `already in openspec/specs/checkout; using that capability instead of redemption`

### Requirement: OpenSpec change folder, output root and date
For the default target `openspec`, the system SHALL write `.openspec.yaml`, `proposal.md`, `tasks.md`, and one `specs/<capability>/spec.md` per capability. They go in `<root>/openspec/changes/<CHANGE_NAME>/`. `<root>` is `--out` when given, and otherwise the repository root found from the workspace. The system SHALL write `--date` into the files, or today's date when `--date` is not given.

#### Scenario: Files written for a mixed selection
- **WHEN** the user runs `add-voucher-redemption --ids R-040,R-041,R-042,R-085,R-100 --date 2026-11-03`
- **THEN** the folder holds exactly `.openspec.yaml`, `proposal.md`, `tasks.md`, `specs/checkout/spec.md` and `specs/voucher-redemption/spec.md`
- **AND** `.openspec.yaml` is exactly `schema: spec-driven`, `created: 2026-11-03`, `x-re-skills-source: requirements/requirements.csv` and `x-re-skills-ids: [R-040, R-041, R-042, R-085, R-100]`
- **AND** stdout ends with `next: openspec validate add-voucher-redemption --strict --no-interactive`

#### Scenario: Default root
- **WHEN** `--out` is not given
- **THEN** the root is the nearest folder above the workspace that holds `.git`; failing that, the nearest folder that holds `requirements/`; failing that, the workspace itself
- **AND** the recorded register path is the workspace's `requirements.csv`, relative to that root, and existing specs and other open changes are read under the same root

### Requirement: Spec delta content
Each spec delta SHALL start with `# Spec Delta: <capability>`. It SHALL have a `## Purpose` section only when the capability is new, and it SHALL list rows under `## ADDED Requirements` or, for IDs already in `openspec/specs/`, under `## MODIFIED Requirements`. Each functional row SHALL produce a level-3 Requirement heading that carries the ID, then an anchor `<!-- <ID> -->`, then the text on one line with the obligation word upper-cased. Quality and constraint rows SHALL NOT appear.

#### Scenario: Added requirement block
- **WHEN** `R-040` with Title "Issue voucher on redemption request" is handed off into a new capability
- **THEN** its heading names `R-040 Issue voucher on redemption request`, the next line is `<!-- R-040 -->`, and the text line contains `the loyalty service SHALL issue a voucher`
- **AND** a row with no Title is named after the first eight words of its text

#### Scenario: Obligation upper-casing
- **WHEN** a handed-off row's text says "the POS should print the remaining balance" and contains no `shall` or `must`
- **THEN** the text says `the POS SHOULD print`, and the run prints a `strict-keyword` warning
- **AND** when `shall` or `must` is present, only those words are upper-cased and `should` and `may` stay lower case

#### Scenario: Modified requirement keeps the existing name
- **WHEN** `R-041` exists in `openspec/specs/checkout/spec.md` under the name "R-041 Voucher validation"
- **THEN** the checkout delta has `## MODIFIED Requirements`, with a heading that keeps that name and the anchor `<!-- R-041 -->`, and has neither `## Purpose` nor `## ADDED`

### Requirement: Scenarios from acceptance criteria or EARS text
The system SHALL turn each acceptance criterion `<ID>.AC<n>` found in `<workspace>/stories/*.md` into a level-4 Scenario named `<AC-ID> <label>`, with `- **GIVEN**`, `- **WHEN**`, `- **THEN**` and `- **AND**` steps, ordered by n. When a row has no usable criterion, the system SHALL derive one scenario named `<ID> main case (derived from the requirement text)` from its EARS text.

#### Scenario: Bullet-form criterion
- **WHEN** the stories hold a bold block labeled `R-040.AC1: Convert 1,000 points`, followed by Given, When, Then and And bullets
- **THEN** the scenario `R-040.AC1 Convert 1,000 points` has GIVEN, WHEN, THEN and AND steps in that order
- **AND** one blank line may separate the label from its bullets, Flag/Note bullets are skipped, `But` becomes `AND`, and text in code fences is ignored

#### Scenario: Table-row and inline criteria with an inner "and"
- **WHEN** a stories table row with ID `R-042.AC1`, or a line `R-042.AC1: Given ..., when ..., then ...`, reads "Given a member with 480 posted points, when the member requests a voucher, then the loyalty service rejects the request and the response states the 500-point minimum."
- **THEN** the scenario is named `R-042.AC1 Member requests a voucher`, a name taken from up to eight words of the WHEN clause with a leading article dropped
- **AND** its single THEN step keeps "rejects the request and the response states the 500-point minimum", because a step only starts at a keyword after `, `, `; ` or `. `

#### Scenario: Derived scenario from EARS text
- **WHEN** `R-041` has no acceptance criterion and its text starts "WHEN the POS sends a voucher validation request ..., the loyalty service shall return ..."
- **THEN** the derived scenario has a WHEN step with the condition and a THEN step `the loyalty service SHALL return the voucher value to the POS.`
- **AND** WHILE and WHERE clauses become GIVEN steps, and IF clauses become WHEN steps

#### Scenario: Criterion present but without steps
- **WHEN** a row has a criterion that yields no steps, and its text has no EARS clause
- **THEN** the gate does not block it, because a criterion exists, but no scenario is generated and no warning is printed; this gap is not covered by a test

### Requirement: Proposal and tasks content
`proposal.md` SHALL have the sections Why (drafted from the rationales), What Changes, Capabilities (New and Modified), Constraints and Quality Requirements (every `Q` and `C` row verbatim), Impact, Not in this change, and Traceability. `tasks.md` SHALL have one group per capability, then a "Quality requirements and constraints" group. Every task SHALL end with its ID in parentheses.

#### Scenario: Quality and constraint rows stay in the proposal
- **WHEN** quality row `R-085` and constraint row `R-100` are handed off together with functional rows in two capabilities
- **THEN** neither ID appears in a spec delta, and the constraints table has `| R-100 | C | The loyalty service shall implement the TillPoint interface v2.1. |`
- **AND** `tasks.md` has `## 3. Quality requirements and constraints`, with `- [ ] 3.2 Verify R-100 TillPoint interface by inspection against proposal.md (R-100)`

#### Scenario: Functional task and traceability row
- **WHEN** `R-040`, with Verification `test`, is the first task in group 1, and `R-041` is the first task in group 2 in the checkout capability
- **THEN** `tasks.md` has `- [ ] 1.1 Implement R-040 Issue voucher on redemption request; verify by an automated test for scenario R-040.AC1 (R-040)`
- **AND** the Traceability table has `| R-041 | F | must | agreed | S-01 | specs/checkout/spec.md; tasks 2.1 |`

#### Scenario: Why section bounds
- **WHEN** the proposal is generated
- **THEN** the Why text joins the distinct rationales, each ending in `(<ID>).`; it is padded with a stock sentence when it is under 50 characters and cut at a sentence boundary when it is over 1000
- **AND** empty sections read `None.`, empty capability lists read `- None`, and a missing verification method reads `TBD`

### Requirement: spec-kit target
With `--target spec-kit`, the system SHALL write only `<root>/specs/<CHANGE_NAME>/spec.md`, in the spec-kit template, and SHALL NOT create `openspec/`. The file SHALL have one user story per functional row, sorted by priority (`must` is P1, `should` is P2, anything else is P3). It SHALL list requirements by their ID instead of FR-nnn, and SHALL replace each TBD-style placeholder with a NEEDS CLARIFICATION marker.

#### Scenario: spec-kit export with overrides
- **WHEN** the user runs `004-voucher-redemption --target spec-kit --ids R-040,R-042,R-043,R-044,R-085,R-100 --allow-tbd --allow-draft --date 2026-11-03`
- **THEN** `specs/004-voucher-redemption/spec.md` starts with `# Feature Specification: Voucher redemption`, its user stories are ordered P1, P1, P2, P3, and no `openspec/` folder exists
- **AND** it contains `[NEEDS CLARIFICATION: value is TBD in requirements/requirements.csv]`, and acceptance scenarios such as `1. **Given** ..., **When** ..., **Then** ..., **And** ... (R-040.AC1)`

#### Scenario: Sections and title
- **WHEN** the spec-kit file is generated
- **THEN** it has Edge Cases (rows whose text starts with `IF`), Functional Requirements, Constraints (`C` rows), Measurable Outcomes (`Q` rows), and Assumptions, where each left-out row appears as `Not in this feature: <ID> (<reason>)`
- **AND** the title is `--title`, or else the change name with a leading `<digits>-` removed and hyphens turned into spaces, first letter capitalized; `--title` has no effect on the `openspec` target

#### Scenario: Too many clarification markers
- **WHEN** the generated file has more than three NEEDS CLARIFICATION markers
- **THEN** the file is still written, and stdout warns that spec-kit expects at most 3

### Requirement: Existing output needs force
Before it runs the gate, the system SHALL refuse with exit code 1 when the OpenSpec change folder already exists, or, for spec-kit, when `specs/<change>/spec.md` already exists, unless `--force` is given. With `--force`, the system SHALL overwrite the files it generates, delete older generated spec deltas that it no longer writes, and keep hand-written files.

#### Scenario: Second run without force
- **WHEN** the same change was already generated and the user runs the command again without `--force`
- **THEN** the command exits with code 1, and stderr contains `already exists`

#### Scenario: Forced regeneration drops stale generated specs
- **WHEN** a change generated for `R-040` and `R-041` (in two capabilities) is regenerated with `--ids R-040 --force`, after a hand-written `design.md` was added
- **THEN** `specs/checkout/spec.md`, which carries the generated-by mark, is removed, and `design.md` keeps its content

#### Scenario: Ticked tasks are not protected
- **WHEN** `--force` is given and the old `tasks.md` has ticked boxes
- **THEN** `tasks.md` is still replaced, and stdout warns `tasks.md had ticked boxes; --force replaced it`; the refusal message says never to do this, but the code does not prevent it, and no test covers it

### Requirement: Run report, warnings and exit codes
On success, the system SHALL exit with code 0 and print `wrote`, `handed off`, `exception`, `left out`, `warning` and `next` lines to stdout. Non-blocking findings SHALL be printed as warnings and SHALL NOT stop the write. The system SHALL exit with code 1 and a `refused:` message on stderr when it refuses, and with code 2 and an `error:` message on stderr for a usage error.

#### Scenario: Warnings do not block
- **WHEN** a handed-off row has no SHALL or MUST after upper-casing, its anchor plus text is over 500 characters, a scenario lacks a WHEN or GIVEN step or a THEN step, or the ID is also anchored in another folder under `openspec/changes/` (other than `archive`)
- **THEN** the files are written, the command exits with code 0, and stdout prints `strict-keyword`, `too-long`, the missing-step warning, or `id-in-open-change`

#### Scenario: Refusals
- **WHEN** the gate blocks a row, the output already exists without `--force`, or nothing is left to hand off
- **THEN** the command exits with code 1 and prints `refused: <reason>` on stderr

#### Scenario: Vendored copy runs standalone
- **WHEN** `openspec.py` is copied as `to_openspec.py` next to `reqio.py`, and run with `--help` as a plain script
- **THEN** it exits with code 0, and the usage text names `CHANGE_NAME`

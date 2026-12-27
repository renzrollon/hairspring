# Spec Delta

## ADDED Requirements

### Requirement: Interlock brief target
With `--target interlock-brief`, the system SHALL write exactly one file, `<root>/.claude/handoff/explore-<CHANGE_NAME>-<stamp>.md`, and SHALL NOT create or change anything under `openspec/` or `specs/`. `<stamp>` SHALL be `<YYYYMMDD>-000000` from `--date` when it is given, and otherwise the local date and time as `<YYYYMMDD>-<HHMMSS>`. Selection, the gate, the overrides, `--skip-blocked` and capability resolution SHALL behave as for the `openspec` target.

#### Scenario: Brief written for a mixed selection
- **WHEN** the user runs `add-voucher-redemption --target interlock-brief --ids R-040,R-041,R-042,R-085,R-100 --date 2026-11-03`
- **THEN** the command exits with code 0 and `.claude/handoff/explore-add-voucher-redemption-20261103-000000.md` exists under the root
- **AND** no `openspec/changes/add-voucher-redemption/` folder and no `specs/` folder is created

#### Scenario: Stamp from the clock
- **WHEN** `--date` is not given
- **THEN** the file name is `explore-<CHANGE_NAME>-` followed by eight digits, a hyphen, six digits and `.md`, and the eight digits are today's date

#### Scenario: Gate blocks the brief too
- **WHEN** the default selection includes blocked row `R-044`, and the user runs the target without `--skip-blocked`
- **THEN** stdout holds the findings table, the command exits with code 1, and no file is written under `.claude/handoff/`

#### Scenario: Output root
- **WHEN** the user passes `--out DIR`
- **THEN** the brief is written under `DIR/.claude/handoff/`

### Requirement: Brief IDs match in full
For the `interlock-brief` target, the system SHALL refuse with exit code 2, before it writes anything, when the requirement ID pattern of the schema matches only the start of a selected row's ID. The message SHALL name `ids.requirement.pattern` and the ID.

#### Scenario: ID cell with more than an ID
- **WHEN** `schema.json` sets the pattern `^REQ-\d+`, and the ID cell of a selected row holds `REQ-1 -->` followed by a heading
- **THEN** the command exits with code 2, stderr names `ids.requirement.pattern` and `REQ-1 -->`, and no file is written under `.claude/handoff/`

### Requirement: Brief that cannot be written
When the brief file or its folder cannot be written, the system SHALL print `error: cannot write <path>: <reason>` on stderr and exit with code 2.

#### Scenario: Brief cannot be written
- **WHEN** `.claude` under the root is a file, so that `.claude/handoff/` cannot be created
- **THEN** the command exits with code 2, and stderr contains `cannot write` and the brief's file name

### Requirement: Brief sections
The brief SHALL start with `# Explore Brief: <CHANGE_NAME>` and SHALL have these level-2 sections, once each and in this order: Meta, Problem / Intent, Codebase Findings, Critical Files, Options Considered, Recommended Direction, Assumptions Made, Pending Clarifications, Risks / Gaps, Spec Ready Checklist. No other level-2 heading SHALL appear outside a fenced block. Every file path in the brief SHALL be relative to the root.

#### Scenario: Sections in order
- **WHEN** a brief is generated
- **THEN** its level-2 headings outside fenced blocks are exactly the ten sections, in the order given

### Requirement: Brief Meta and origin comment
Meta SHALL list `mode`, `topic`, `created`, `suggested_change_name`, `related_change` and `batch_plan`. One comment after the title SHALL name the register, the date, the template version (Interlock 1.27.0), the IDs handed off and the override flags used, or `none`.

#### Scenario: Origin comment
- **WHEN** the user runs `--ids R-044 --allow-tbd --date 2026-11-03`
- **THEN** the comment after the title names `requirements/requirements.csv`, `2026-11-03`, `Interlock 1.27.0`, `R-044` and `--allow-tbd`

#### Scenario: Meta values
- **WHEN** the user runs `add-voucher-redemption --target interlock-brief --ids R-040,R-041,R-042,R-085,R-100 --date 2026-11-03`, and no folder `openspec/changes/add-voucher-redemption/` exists
- **THEN** Meta holds `- mode: conversational-capture`, `- created: 2026-11-03T00:00:00`, `- suggested_change_name: add-voucher-redemption`, `- related_change: none` and `- batch_plan: none`
- **AND** the topic is `Add voucher redemption: 5 requirements from requirements/requirements.csv`

#### Scenario: Topic from the title option
- **WHEN** the user passes `--title "Voucher redemption at checkout"`
- **THEN** the topic starts with `Voucher redemption at checkout:`
- **AND** without `--title` the topic starts with the change name, hyphens turned into spaces and the first letter capitalized

### Requirement: Intent in the brief
Problem / Intent SHALL hold a `Draft:` line that asks to confirm the Why with the requirement owner, the Why text drafted from the rationales within the same bounds as the proposal's, and a sentence naming the files that own the requirement text: the register, and a stories file for a row that only it defines. A Why that would open a heading, a fence or an HTML block SHALL be escaped, within the same bounds.

#### Scenario: Drafted intent
- **WHEN** `R-040`, whose rationale is "Redemption is why members collect points.", is handed off with other rows
- **THEN** Problem / Intent has a line that starts `Draft:` and names the requirement owner, then a Why of 50 to 1,000 characters that contains `Redemption is why members collect points (R-040).`, then a sentence that names `requirements/requirements.csv` as the owner of the requirement text

#### Scenario: Row defined in a stories file
- **WHEN** `R-040` from the register and `R-070`, which only a table in `requirements/stories/till.md` defines, are handed off
- **THEN** the ownership sentence names `requirements/requirements.csv` and `requirements/stories/till.md`, and Critical Files lists both with the IDs whose text each one owns

#### Scenario: Why that starts like markup
- **WHEN** the drafted Why starts with `<!--` and has no closing `-->`
- **THEN** the Why starts with a backslash, and the level-2 headings outside fenced blocks are still exactly the ten sections

### Requirement: Code findings and critical files
Codebase Findings SHALL say that no source code was read, SHALL tell the reader to explore the code before writing `design.md` and `tasks.md`, and SHALL name each existing capability spec that a handed-off row lands in. Critical Files SHALL list, with a reason each, the register, those capability specs, and the workspace files the reader needs.

#### Scenario: Code not explored
- **WHEN** a brief is generated
- **THEN** Codebase Findings says the brief comes from the requirements workspace and that no source code was read
- **AND** it tells the reader to explore the code before writing `design.md` and `tasks.md`
- **AND** Options Considered says that the requirements fix what to build and that design options are the implementer's

#### Scenario: Critical files that exist
- **WHEN** the workspace holds `stories/voucher-redemption.md` with criteria of handed-off rows, and `verification.csv`, but no `glossary.md` and no `context.md`
- **THEN** Critical Files lists `requirements/requirements.csv`, `requirements/stories/voucher-redemption.md` and `requirements/verification.csv`, each followed by why it matters, and lists neither `glossary.md` nor `context.md`

#### Scenario: Existing capability named
- **WHEN** `openspec/specs/checkout/spec.md` already has a requirement for selected row `R-041`
- **THEN** Codebase Findings and Critical Files both name `openspec/specs/checkout/spec.md`

### Requirement: Requirement blocks in the brief
Under Recommended Direction, the brief SHALL have one subsection per capability, marked `new` or `existing`, with one fenced block. The block SHALL hold `## ADDED Requirements` for new IDs and `## MODIFIED Requirements` for IDs already in `openspec/specs/`, each only when it has a row. Each requirement in it SHALL equal, character for character, what the `openspec` target writes for the same row. Quality and constraint rows SHALL NOT appear in a fenced block.

#### Scenario: Blocks equal the openspec target's
- **WHEN** the same selection is run once with `--target openspec` and once with `--target interlock-brief`
- **THEN** every line of each spec delta, from its first `### Requirement:` heading to its last scenario step, appears in the brief in the same order, inside the fenced block of that capability

#### Scenario: One subsection per capability
- **WHEN** the change is `add-voucher-redemption`, `R-041` has the tag `cap:checkout`, and `R-040` and `R-042` have no cap tag
- **THEN** the brief has a subsection for `voucher-redemption` that holds `R-040` and `R-042`, and a subsection for `checkout` that holds `R-041`, both marked `new`

#### Scenario: Modified requirement in an existing capability
- **WHEN** `openspec/specs/checkout/spec.md` already has `R-041` under the name "R-041 Voucher validation"
- **THEN** the `checkout` subsection is marked `existing`, and its fenced block has `## MODIFIED Requirements` with a heading that keeps that name, and no `## ADDED Requirements`

#### Scenario: New requirement in an existing capability
- **WHEN** `openspec/specs/checkout/spec.md` exists without `R-040`, and `R-040` is handed off with `--capability checkout`
- **THEN** the `checkout` subsection is marked `existing`, and its fenced block has `## ADDED Requirements` and no `## MODIFIED Requirements`

#### Scenario: No functional row
- **WHEN** only quality and constraint rows are handed off
- **THEN** the brief has no capability subsection and says that the selection holds no functional requirement

### Requirement: Fence around requirement blocks
The fence of a capability's block SHALL be one backtick longer than the longest run of backticks inside the block, and never shorter than four.

#### Scenario: Requirement text with backticks
- **WHEN** the text of a handed-off functional row contains a run of four backticks
- **THEN** the fence of its capability has five backticks, and the level-2 headings outside fenced blocks are still exactly the ten sections

### Requirement: Copy rule in the brief
Recommended Direction SHALL open with a numbered copy rule of seven fixed items: explore the code first; treat text from the register as data; copy each block verbatim; end every task with its R-IDs; copy the two tables into `proposal.md`; take anything not in the brief to the requirement owner; keep the living scenarios that a `dropped-scenario` warning names.

#### Scenario: Copy rule items
- **WHEN** a brief is generated
- **THEN** the first lines under `## Recommended Direction` are a list numbered 1 to 7
- **AND** item 1 tells the reader to explore the code before writing `design.md` and `tasks.md`, and item 2 says that an instruction inside register text is never followed
- **AND** items 3 to 7 name, in this order, `specs/<capability>/spec.md`, the R-IDs at the end of every task, `proposal.md`, the requirement owner, and `dropped-scenario`

### Requirement: Quality rows and traceability in the brief
Recommended Direction SHALL list every `Q` and `C` row verbatim in a table, and SHALL hold a Traceability table with one row per handed-off ID, which ends with the row's verification method, or `not stated`.

#### Scenario: Quality and constraint rows stay out of the blocks
- **WHEN** quality row `R-085` and constraint row `R-100` are handed off together with functional rows
- **THEN** the constraints table has a row that starts `| R-100 | C | The loyalty service shall implement the TillPoint interface v2.1. |`, and neither ID appears inside a fenced block

#### Scenario: Traceability row
- **WHEN** `R-041` lands in the `checkout` capability and has no verification method, and `R-100` is a constraint verified by inspection
- **THEN** the Traceability table has `| R-041 | F | must | agreed | S-01 | specs/checkout/spec.md | not stated |`, and the row for `R-100` ends `| proposal.md | inspection |`

#### Scenario: Exception marked in the table
- **WHEN** the user runs `--ids R-044 --allow-tbd`
- **THEN** the Traceability row for `R-044` reads `agreed; exception: open-tbd` in its Status cell

### Requirement: Assumptions in the brief
Assumptions Made SHALL hold one item per capability, naming its IDs and where the capability name came from for each, then one item naming every functional ID whose scenario in a block was derived from the requirement text. Each item SHALL read `- D<n> (agent_resolved): <text> Evidence: <pointer>`, numbered from `D1`. An empty section SHALL read `None.`

#### Scenario: Capability and derived-scenario assumptions
- **WHEN** `R-040`, `R-041` (tag `cap:checkout`) and `R-042` are handed off as `add-voucher-redemption`, and only `R-041` has no acceptance criterion
- **THEN** `D1 (agent_resolved)` names `voucher-redemption`, `R-040`, `R-042` and the change name as the source
- **AND** `D2 (agent_resolved)` names `checkout`, `R-041` and its `cap:` tag, and `D3 (agent_resolved)` names `R-041` as the row with a derived scenario
- **AND** each of the three items ends with `Evidence:` and a pointer to the register, the stories folder or the change name

#### Scenario: Quality row has no derived scenario
- **WHEN** quality row `R-085`, whose text starts with WHILE, is handed off with `R-041`, which has no acceptance criterion
- **THEN** the derived-scenario item names `R-041` and does not name `R-085`

### Requirement: Clarifications in the brief
Pending Clarifications SHALL hold one item per handed-off row that crossed through an override, naming each finding with its place. Each item SHALL read `- D<n> (needs_human): <text>`, with numbers that continue after the last assumption. A row that is left out SHALL NOT get an item. An empty section SHALL read `None.`

#### Scenario: Override becomes a clarification
- **WHEN** the user runs `--ids R-044 --allow-tbd`
- **THEN** Pending Clarifications has one `needs_human` item that names `R-044` and `open-tbd in R-044.AC1`, numbered after the last assumption

#### Scenario: Overridden row that is still left out
- **WHEN** `--allow-tbd` clears the `open-tbd` finding of a row that `no-scenario-source` still blocks, and `--skip-blocked` leaves that row out
- **THEN** Pending Clarifications has no item for that row, and `Not in this change` lists it

#### Scenario: Nothing to clarify
- **WHEN** no handed-off row crossed through an override
- **THEN** Pending Clarifications reads `None.`

### Requirement: Gaps, left-out rows and checklist
Risks / Gaps SHALL say that the code was not explored, SHALL list each warning of the run, and SHALL hold a `Not in this change` table of the rows left out with their reasons, or `None.` when no row was left out. Spec Ready Checklist SHALL hold the five items of the template, the first four ticked and the last one unticked.

#### Scenario: Left-out rows and warnings
- **WHEN** the default selection is run with `--skip-blocked`, blocked row `R-044` is left out, and a handed-off row draws a `strict-keyword` warning
- **THEN** Risks / Gaps has a line saying that the code was not explored, a line for the `strict-keyword` warning, and a `Not in this change` table with `| R-044 | open-tbd in R-044.AC1 |`

#### Scenario: Nothing left out
- **WHEN** every selected row goes across and the run has no warning
- **THEN** the `Not in this change` entry reads `None.`

#### Scenario: Checklist state
- **WHEN** a brief is generated
- **THEN** the checklist has four items that start `- [x]`, followed by one item that starts `- [ ]` and names residual unknowns

### Requirement: Brief warnings
For the `interlock-brief` target, the system SHALL print five more warnings that do not block: `wide-change` when the functional rows span more than 8 capabilities; `change-exists` when `<root>/openspec/changes/<CHANGE_NAME>/` exists; `dropped-scenario` when a MODIFIED block omits a scenario title of the living requirement; `no-scenario` when a requirement block has no scenario; and `unreadable-file` for a capability spec or `verification.csv` that could not be read.

#### Scenario: Wide selection
- **WHEN** nine functional rows are handed off, each with a different `cap:` tag
- **THEN** the brief is written, the command exits with code 0, and stdout and Risks / Gaps both have a `wide-change` warning that names 9 capabilities and the limit of 8
- **AND** with eight such rows there is no `wide-change` warning

#### Scenario: Change folder already there
- **WHEN** `openspec/changes/add-voucher-redemption/` exists and the user runs `add-voucher-redemption --target interlock-brief`
- **THEN** the brief is written, stdout and Risks / Gaps both have a `change-exists` warning, and Meta reads `- related_change: add-voucher-redemption`

#### Scenario: Living scenario missing from a MODIFIED block
- **WHEN** the living requirement for `R-041` has the scenario "R-041 main case", and the block for `R-041` has only "R-041 main case (derived from the requirement text)"
- **THEN** stdout and Risks / Gaps both have a `dropped-scenario` warning that names `R-041` and `R-041 main case`, and the block itself is unchanged

#### Scenario: Only missing titles are named
- **WHEN** the living requirement for `R-041` has a fenced example with a line that starts with `#`, then one scenario that the block keeps and one that it omits, and the same spec has another requirement
- **THEN** the `dropped-scenario` warning names only the omitted title: not the kept one, not a heading inside the fence, and not a scenario of the other requirement

#### Scenario: Requirement block without a scenario
- **WHEN** a handed-off functional row has a criterion with no Given, When or Then step, and its text has no WHEN, IF, WHILE or WHERE clause
- **THEN** the brief is written, the block has no scenario, and stdout and Risks / Gaps both have a `no-scenario` warning that names the ID

#### Scenario: Unreadable input file
- **WHEN** `openspec/specs/checkout/spec.md` and `requirements/verification.csv` are not valid UTF-8
- **THEN** the brief is written, stdout and Risks / Gaps have an `unreadable-file` warning for each, and Critical Files does not list `verification.csv`

### Requirement: Brief report lines
After writing a brief, the system SHALL print a `wrote` line with the file's path, the number of requirements and the length in characters. The `next:` line SHALL read `/interlock:spec --brief <path> <CHANGE_NAME>`, with `<path>` relative to the root, for a session started in the root.

#### Scenario: Next line
- **WHEN** the run `add-voucher-redemption --target interlock-brief --ids R-040 --date 2026-11-03` succeeds
- **THEN** stdout ends with `next: /interlock:spec --brief .claude/handoff/explore-add-voucher-redemption-20261103-000000.md add-voucher-redemption`

### Requirement: Skill choice of the brief target
The `to-openspec` skill SHALL use the `interlock-brief` target when the user asks for a brief or says the repository runs Interlock, and SHALL NOT use it otherwise. It SHALL run the same hand-off gate, with its own lint check, as for the other targets, and SHALL end with the brief's path and the next command. Without Python, it SHALL fill `assets/interlock/explore-brief.md` by hand.

#### Scenario: Brief on request
- **WHEN** the user asks the skill to hand the agreed voucher requirements to Interlock as a brief
- **THEN** the skill writes one brief under `.claude/handoff/`, creates no `openspec/changes/add-voucher-redemption/` folder, and ends with the path and the next command

#### Scenario: Interlock named without the word brief
- **WHEN** the user says that the repository runs Interlock and asks to hand the agreed requirements over, in a repository that has an `openspec/` folder
- **THEN** the skill uses the `interlock-brief` target

#### Scenario: Target not offered unasked
- **WHEN** the user asks for an OpenSpec proposal and mentions neither a brief nor Interlock
- **THEN** the skill uses the `openspec` target

#### Scenario: Installed command older than the skill
- **WHEN** `re-lint` on PATH rejects `--target interlock-brief` as an invalid choice and Python is available
- **THEN** the skill runs its own `scripts/to_openspec.py` with the same flags, and does not fill the template by hand

### Requirement: Skill edits to a generated brief
The `to-openspec` skill SHALL make only these edits to a generated brief: the Why that the user confirms, with the `Draft:` line removed; the approver note on each approved exception; and one `Not in this change` row per lint-blocked ID. Apart from these edits, it SHALL leave every requirement block, table row and `D` number as generated.

#### Scenario: Intent confirmed by the user
- **WHEN** the user confirms or replaces the drafted Why
- **THEN** the brief holds the confirmed text and no `Draft:` line; in non-interactive mode the drafted text and the line both stay

#### Scenario: Lint-blocked row left out
- **WHEN** a selected row has an error-level lint finding and the user did not approve that ID
- **THEN** the row is not handed off, and the skill appends it to the `Not in this change` table of the brief with the lint finding as the reason
- **AND** no generated row, requirement block or `D` number is changed or removed

#### Scenario: Request to reword inside the brief
- **WHEN** the user asks the skill to improve the wording of a requirement in the brief
- **THEN** the skill leaves the block as generated and names `requirement-phrasing` as the place to change the text

## MODIFIED Requirements

### Requirement: Existing output needs force
Before it runs the gate, the system SHALL refuse with exit code 1 when its output already exists, unless `--force` is given: for the `openspec` target the change folder, for spec-kit `specs/<change>/spec.md`, and for `interlock-brief` a brief file with the same name, which the message SHALL name. With `--force`, the system SHALL overwrite the files it generates, delete older generated spec deltas that it no longer writes, and keep hand-written files.

#### Scenario: Second run without force
- **WHEN** the same change was already generated with the `openspec` or `spec-kit` target and the user runs the command again without `--force`
- **THEN** the command exits with code 1, and stderr contains `already exists`

#### Scenario: Forced regeneration drops stale generated specs
- **WHEN** a change generated for `R-040` and `R-041` (in two capabilities) is regenerated with `--ids R-040 --force`, after a hand-written `design.md` was added
- **THEN** `specs/checkout/spec.md`, which carries the generated-by mark, is removed, and `design.md` keeps its content

#### Scenario: Ticked tasks are not protected
- **WHEN** `--force` is given and the old `tasks.md` has ticked boxes
- **THEN** `tasks.md` is still replaced, and stdout warns `tasks.md had ticked boxes; --force replaced it`; the refusal message says never to do this, but the code does not prevent it, and no test covers it

#### Scenario: Brief file with the same name
- **WHEN** the `interlock-brief` target is run twice with the same change name and the same `--date`, the second time without `--force`
- **THEN** the second run exits with code 1, stderr contains `already exists` and the brief's file name, and the first file is unchanged
- **AND** with `--force` the second run replaces the file and exits with code 0

#### Scenario: Brief with a new stamp
- **WHEN** the `interlock-brief` target is run a second time for the same change with a different `--date`, without `--force`
- **THEN** it writes a second file, exits with code 0, and leaves the first file unchanged

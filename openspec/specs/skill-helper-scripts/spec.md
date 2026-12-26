# skill-helper-scripts Specification

## Purpose
Seven skills ship a deterministic, stdlib-only Python 3.9+ helper script of their own, kept in that skill's `scripts/` folder and not vendored from `packages/re-lint`: `check_candidates.py` (artifact-mining), `analyze_responses.py` (questionnaire-builder), `mine_terms.py` (glossary), `check_glossary.py` (domain-model), `spec_tool.py` (spec-assembler), `check_states.py` (state-model) and `check_stories.py` (user-story-refiner). Each one checks or derives a single work product, prints text or JSON, and follows the same exit-code convention: 0 when there is nothing to report, 1 when there are findings, and 2 on usage, read or parse errors, including argparse usage errors. The tests live in `tests/skill_scripts/test_*.py`.

## Requirements

### Requirement: artifact-mining candidate register shape is checked
`check_candidates.py` SHALL read a candidate register CSV, which is the positional `file` argument or `<root>/requirements/candidates.csv` by default. It MUST require the header to begin with exactly `ID, Statement, Type, Technique, Source, Location, Quote, Disposition, Reason, Owner, Kano, Requirement`. A different header MUST produce one `header` error and stop the check. Extra trailing columns MUST produce a `header` warning. For each non-blank row it MUST report these errors: `invalid-id` when the ID does not match the candidate prefix followed by at least the configured number of digits (default `CAN-` and 3), `duplicate-id`, `missing-field` for each empty column among ID through Reason, and `invalid-enum` for a Type, Technique, Disposition or Kano value outside the allowed set. It MUST also report `missing-owner` when Disposition is `confirm` and Owner is empty, and `invalid-requirement-ref` for each space-separated Requirement value that is not a requirement ID (default `R-` and 3 digits). A Quote longer than 300 characters MUST produce a `quote-too-long` warning. ID prefixes and digit counts MUST come from the `ids` object of `--schema`, or from `<root>/requirements/schema.json` when that file exists.

#### Scenario: Wrong header stops the check
- **WHEN** the first row of the register does not begin with the twelve fixed columns in order
- **THEN** the only finding is a `header` error on line 1, and the script exits 1

#### Scenario: Schema overrides the candidate prefix
- **WHEN** `requirements/schema.json` sets a different `candidate` prefix and the register uses that prefix
- **THEN** those IDs are not reported as `invalid-id`

### Requirement: artifact-mining candidate quotes are verified at the cited location
For every row with a non-empty Quote, `check_candidates.py` SHALL check the Location against files under `--root` (default `.`). A Location that starts with the source ID prefix (default `S-` plus digits) MUST produce only an `unverified-location` info finding. A Location that contains a backslash MUST produce a `bad-location` error. A missing file MUST produce a `location-not-found` error. For `path:N` or `path:N-M`, the script MUST search for the quote in lines `N - window` to `M + window`, where `--window` defaults to 2. A start or end outside the file MUST produce a `bad-location` error, and a quote not found in that range MUST produce a `quote-not-found` error. For `path#anchor` where the path ends in `.md` and the anchor is an evidence row label (`C`, `W`, `O`, `T` or `N` followed by digits), the script MUST find the Markdown table rows whose first cell, with spaces, backticks and asterisks stripped, is that label. When the file has no such row it MUST produce an `anchor-not-found` error, and when the quote is in none of those rows it MUST produce a `quote-not-found` error. For any other `path#anchor` and for a bare `path`, the script MUST search the whole file, and it does not check that the anchor exists. A bare `path` that matches MUST still produce a `no-line` warning. Matching MUST ignore differences in whitespace. Splitting the quote on `...` or `…` MUST require the parts to occur in order. A personal-data mask (`[redacted]`, `[name]`, `[member]`, `[email]`, `[phone]`, `[address]`, `[nric]`, `[card]`, `[id]`, case-insensitive) MUST act as a gap. A quote made only of masks and gaps never matches.

#### Scenario: Fabricated quote
- **WHEN** a row cites `docs/brief.md:3` and its Quote does not appear in lines 1 to 5 of that file
- **THEN** a `quote-not-found` error is reported for that candidate, and the script exits 1

#### Scenario: Masked personal data still matches
- **WHEN** a Quote replaces a member's name with `[name]` and the rest of the text appears at the cited lines
- **THEN** no quote error is reported for that row

#### Scenario: Row label with no row
- **WHEN** a row cites `requirements/elicitation/interview-support-lead.md#C9` and no table row in that file has `C9` as its first cell
- **THEN** an `anchor-not-found` error is reported for that candidate, and the script exits 1

#### Scenario: Quote in another row
- **WHEN** a row cites `requirements/elicitation/interview-support-lead.md#C3` and its Quote appears only in row `C5` of that file
- **THEN** a `quote-not-found` error is reported for that candidate

#### Scenario: Label used in two tables
- **WHEN** `O2` labels a row in the capture table and a row in the debrief table, and the Quote appears in the debrief row
- **THEN** no quote error is reported for that row

#### Scenario: Heading anchor
- **WHEN** a row cites `docs/terms.md#section-4` and its Quote appears anywhere in that file
- **THEN** no quote error is reported, whether or not the file has that heading

#### Scenario: Line anchor
- **WHEN** a row cites `legacy/post.sql#L12` or `docs/brief.md#L12` and its Quote appears anywhere in that file
- **THEN** no anchor or quote error is reported for that row

#### Scenario: Label anchor on a file that is not Markdown
- **WHEN** a row cites `survey/answers.csv#C6` and its Quote appears anywhere in that file
- **THEN** no anchor or quote error is reported for that row

### Requirement: artifact-mining checker output and exit codes
`check_candidates.py` SHALL accept `--format text|json` (default `text`). In text mode, it MUST print each finding as `<file>:<line>: <severity> [<rule>] <id>: <message>`, then one line per evidence file checked, `evidence <path>: <c> capture rows, <l> labeled rows checked`, then a summary line with the error count and the count of other findings. `<file>` and `<line>` name the register for a register finding and the evidence file for an evidence finding, and `<id>` is the candidate ID or the row label. A finding about a whole evidence file (`unmined-evidence-file`, `no-capture-rows`) has line 1 and an empty `<id>`, as the register's `header` findings do. In JSON mode, it MUST print an object with `file`, `errors`, a `findings` list, where each finding has `severity`, `rule`, `file`, `line`, `id` and `message`, and an `evidence` list, where each entry has `file`, `capture_rows` and `labeled_rows`. It MUST exit 0 when there are no error-severity findings, even if warnings or info findings were printed. It MUST exit 1 when at least one error exists. It MUST exit 2 when `--window` is negative, the register file does not exist, an `--evidence` path does not exist or lies outside `--root`, the file is empty, or the schema JSON or the CSV cannot be parsed or decoded.

#### Scenario: Missing register
- **WHEN** the script runs in a folder that has no `requirements/candidates.csv` and no file argument is given
- **THEN** it writes `error: <path> not found` to stderr and exits 2

#### Scenario: Missing evidence file
- **WHEN** `--evidence` names a file that does not exist
- **THEN** the script writes `error: <path> not found` to stderr and exits 2

#### Scenario: Evidence file outside the root
- **WHEN** `--evidence` names a file outside `--root`
- **THEN** the script writes `error: <path> is outside --root` to stderr and exits 2

#### Scenario: Evidence finding names its file
- **WHEN** an evidence finding is printed with `--format json`
- **THEN** its `file` is the evidence file's path relative to `--root` in POSIX form, and its `id` is the row label

#### Scenario: Rows checked are counted
- **WHEN** an evidence file with 12 capture rows and 20 labeled rows is checked in text mode
- **THEN** the output holds the line `evidence requirements/elicitation/interview-support-lead.md: 12 capture rows, 20 labeled rows checked`

### Requirement: questionnaire-builder responses are matched to planned items
`analyze_responses.py` SHALL read item definitions from `--items` (default `<folder>/form-import.csv`, whose required columns are `ID, Type, Title, HelpText, Required, Options, ScaleMin, ScaleMax, MinLabel, MaxLabel`). It SHALL read the analysis plan from `--analysis` (default `<folder>/analysis.csv`, whose required columns are `Item, Hypothesis, Metric, Threshold, MinN`). It SHALL read a required `--responses` export CSV with one row per respondent. The positional `folder` defaults to `.`. For each plan row, the script MUST find the response column whose header equals the item Title, ignoring case and whitespace. When no header matches, it MUST look for a header that begins with the item ID followed by a space, `.`, `:`, `)`, `-` or the end of the header. The script MUST record a finding, and write a note to the row, when the item is not in the items file or when no response column matches. It MUST also record findings for an item Type outside `section, scale, single, multi, dropdown, short, paragraph`, and for duplicate non-section question titles.

#### Scenario: Header renamed but prefixed with the item ID
- **WHEN** the export column is titled `Q01. How often (renamed)?` and the plan row names item `Q01`
- **THEN** the item's answers are read from that column and its result is computed

#### Scenario: Unmatched column
- **WHEN** no export column matches the item's Title or ID prefix
- **THEN** the row's Notes is `response column not found`, and the script exits 1

### Requirement: questionnaire-builder metrics and results are computed and written
`analyze_responses.py` SHALL support these metrics. `top2` and `bottom2` are the share of answers in the two highest or two lowest scale points. `median` and `mean` apply to scale items. `share:<option>` applies to a scale point, or to an Option of a single, dropdown or multi item; multi answers are split on `;` or `,`. `themes` applies to short and paragraph items, which are counted but not computed. For each plan row, the script MUST write `N`, `Missing`, `Distribution`, `Value` (a percentage with one decimal place for a share, a number with up to two decimal places otherwise), `Result` and `Notes`. Threshold MUST be an operator (`>=`, `<=`, `>`, `<`, `=`) and a number. A share threshold MUST be a percentage or a fraction no greater than 1. Result MUST be one of these values:
- `manual` for `themes`.
- `inconclusive` when Threshold or MinN is empty or `TBD`, or when N is below MinN. The Notes explain which.
- `supported` or `not supported` when the value is compared with the threshold.

The script MUST leave Result empty and record a finding when MinN is not a whole number, when a metric does not fit the item type, when a threshold cannot be parsed, or when the share target is not a scale point or Option. Scale answers off the ScaleMin to ScaleMax range, and single or dropdown answers outside the Options, MUST be excluded from the count and noted.

#### Scenario: Planned metrics computed
- **WHEN** a scale item with three valid answers (2, 4, 5 on a 1 to 5 scale) is planned as `top2` with Threshold `>=60%` and MinN 3
- **THEN** the row gets N `3`, Distribution `1=0; 2=1; 3=0; 4=1; 5=1`, Value `66.7%` and Result `supported`

#### Scenario: Share threshold without a percent sign
- **WHEN** a `top2` row has Threshold `>=60`
- **THEN** the row records a finding that a share threshold must be a percentage, and the script exits 1

### Requirement: questionnaire-builder analysis output and exit codes
`analyze_responses.py` SHALL write the filled sheet to `--out`. When `--out` is not given, it MUST overwrite the analysis file. The sheet MUST be written even when findings exist. It MUST keep the plan's header when that header begins with `Item, Hypothesis, Metric, Threshold, MinN, N, Missing, Distribution, Value, Result, Notes`, and use exactly those eleven columns otherwise. It MUST print a summary in `--format text` (the default) or `--format json` (`respondents`, `out`, `findings`, `items`). It MUST exit 0 when every planned item was computed, 1 when there were findings, and 2 when an input file is missing, is empty, lacks required columns, or cannot be parsed as CSV.

#### Scenario: Items file missing columns
- **WHEN** `form-import.csv` has only the columns `ID,Title`
- **THEN** the script writes `error: ... missing columns ...` to stderr and exits 2 without writing the sheet

### Requirement: glossary term mining counts candidates across files
`mine_terms.py` SHALL take one or more file or directory `PATH` arguments. It MUST scan directories recursively. It MUST skip version-control, dependency, cache and build directories (for example `.git`, `node_modules`, `vendor`, `dist`), files larger than `--max-bytes` (default 1000000), binary files, and lines longer than 2000 characters. Inside directories it MUST read only the default text and code extensions, or the list given by `--ext`. The script MUST count three kinds of candidate:
- Acronyms: 2 to 5 upper-case characters, excluding a built-in list of keyword and protocol acronyms.
- Code identifiers: snake, CONSTANT, camel and Pascal case, split into words with leading accessor verbs and trailing technical suffixes such as `id` and `dto` removed.
- Prose words and phrases: up to `--max-words` words (1 to 4, default 3) that contain no stopword. `of` may join two words.

URLs, email addresses and work-product IDs such as `R-001` MUST NOT be counted. Code files MUST also use a code-keyword stoplist for their prose. Forms that differ only in case, final-word plural or identifier style MUST be merged into one candidate, and the spellings seen MUST be listed as variants. `--kinds` limits the kinds counted, and `--stopwords FILE` adds stopwords.

#### Scenario: Identifier and prose forms merge
- **WHEN** one file contains `PointsTransaction` and another contains the prose words `points transactions`
- **THEN** a single candidate is listed for them, with both spellings among its variants

### Requirement: glossary term mining compares against the glossary and reports
`mine_terms.py` SHALL drop candidates seen fewer than `--min-count` times (default 2) or in fewer than `--min-files` files (default 1). It SHALL sort candidates by count, then file count, then term, and list at most `--top` of them (default 50; 0 lists all). The output MUST have the columns `Term, Kind, Count, Files, Variants, In glossary, Locations`, with at most three locations, and MUST be printed in `--format text|csv|json|md`. With `--glossary FILE`, the script MUST read the first Markdown table that has a `Term` column. Each candidate MUST be marked `term`, `synonym` or `abbreviation`, matching the table's Term, Synonyms and Abbreviation columns, or `no` when it matches none of them. The glossary file itself MUST NOT be scanned as evidence of usage. `--only-new`, which needs `--glossary`, MUST list only the `no` candidates. The script MUST print a scan summary to stderr and MUST never write the glossary. It MUST exit 1 only when `--glossary` is given and at least one listed candidate is `no`, and exit 0 otherwise. It MUST exit 2 in any of these cases:
- `--only-new` without `--glossary`.
- `--max-words` outside 1 to 4.
- `--min-count` or `--min-files` below 1, or a negative `--top`.
- An unknown kind.
- A missing path or glossary.
- An unreadable stopwords file.
- A glossary with no `Term` table.
- No readable file scanned.

#### Scenario: Unknown candidate with a glossary
- **WHEN** `--glossary requirements/glossary.md` is given and a listed candidate matches no term, synonym or abbreviation in it
- **THEN** that candidate shows `no` in the `In glossary` column, and the script exits 1

#### Scenario: Only-new without glossary
- **WHEN** `--only-new` is passed without `--glossary`
- **THEN** the script writes `mine_terms.py: error: --only-new needs --glossary` to stderr and exits 2

### Requirement: domain-model diagram classes are read from Mermaid
`check_glossary.py` SHALL read the Markdown file given as `model`. It MUST check the Nth fenced `mermaid` block (`--block N`, default 1) whose first significant line is `classDiagram`, `classDiagram-v2` or `erDiagram`. From a class diagram, it MUST collect classes from class declarations (including `["label"]` labels), annotation lines, relationship lines and `Name : member` lines. It MUST collect attribute names from class bodies and member lines, and skip methods. Classes annotated `<<enumeration>>` MUST NOT be checked. From an ER diagram, it MUST collect entities from entity blocks, relationship lines and bare names, and use the second token of each entity-body line as an attribute. A line it cannot parse MUST cause exit 2 with the line number. No matching block, and a `--block` out of range, MUST also cause exit 2.

#### Scenario: Enumerations are skipped
- **WHEN** a class diagram contains `class Tier { <<enumeration>> ... }` and the glossary has no `Tier` term
- **THEN** no `class-without-term` finding is reported for `Tier`

#### Scenario: Unparseable diagram line
- **WHEN** a classDiagram block contains a line that matches none of the supported forms
- **THEN** the script writes `cannot parse` with the line number to stderr and exits 2

### Requirement: domain-model classes are cross-checked with glossary terms
`check_glossary.py` SHALL read the glossary from `--glossary`. When `--glossary` is not given, it MUST try, in order, `glossary.md` in the model folder's parent folder, `glossary.md` in the model's own folder, and `requirements/glossary.md` relative to the current directory. The glossary MUST be read from the first Markdown pipe table outside code fences that has a `Term` column, or from a `.csv` file with a `Term` column. Columns whose header contains `synonym` or `abbreviation` give alternative names. Notes in parentheses and text after `:` in those cells are dropped. A `Status` of `deprecated` makes a term an alternative name. Names MUST be compared without case, spacing or punctuation, and a trailing `s` MUST be ignored on names longer than three characters. The script MUST report these findings:
- `class-without-term`: a class matches no term or alternative name.
- `class-named-after-synonym`: a class matches only a synonym, abbreviation or deprecated term.
- `duplicate-concept`: two or more classes map to one term.
- `term-without-class`: a non-deprecated term matches no class, label or synonym, and no attribute.

A term that matches an attribute MUST be reported as info (`term modeled as attribute`), not as a finding. Names given in repeatable, comma-separated `--ignore` values MUST be skipped. The script MUST print `--format text` (the default) or `--format json`. It MUST exit 0 with no findings and 1 with findings. It MUST exit 2 when the model cannot be read, the glossary cannot be found, or the glossary has no `Term` table.

#### Scenario: Class named after a synonym
- **WHEN** the glossary lists term `Member` with synonym `Customer`, and the diagram declares class `Customer`
- **THEN** a `class-named-after-synonym` finding is reported for `Customer`, and the script exits 1

#### Scenario: Ignore a recorded non-object term
- **WHEN** a glossary term has no class and is passed with `--ignore`
- **THEN** no `term-without-class` finding is reported for it

### Requirement: spec-assembler prints blocks, summary and trace views
`spec_tool.py` SHALL provide the subcommands `blocks`, `summary`, `trace` and `check`. A subcommand is required. Each subcommand MUST read requirements from `--requirements`. When `--requirements` is not given, the script MUST walk up from the current directory to the first folder that contains `.git`, looking for `<workspace>/requirements.csv`; the workspace name comes from `requirements/schema.json` and defaults to `requirements`. Only rows whose ID matches `R-` followed by three or more digits are used. By default every status except `withdrawn` and `rejected` is in scope; `--status-in S1,S2` replaces that set. The subcommands MUST print the following:
- `blocks`: for each requirement in scope, a `#### R-nnn` block with the verbatim Text, an attribute line (Type, Priority, Status and Source, using `TBD` when empty, plus any non-empty optional columns) and `Rationale:`. `--type F,Q,C` filters by type. `--ids` selects exact IDs in the given order, ignores `--type` and `--status-in`, and causes exit 2 for an unknown ID. `--stories DIR` appends each story's acceptance-criterion lines from its stories file.
- `summary`: Markdown tables of Type x Status and Type x Priority counts with totals, then an `Excluded from this document: N (...)` line when any rows are out of scope.
- `trace`: a table of requirement to Sources, Decisions, Code, Tests and Other, built from `--trace` or `<workspace>/trace/trace.csv`. When neither exists, a fallback table of Source and Links with a notice. An explicit `--trace` path that does not exist causes exit 2.

#### Scenario: Summary counts exclude withdrawn rows
- **WHEN** `summary` runs on a register with one agreed F, one draft Q and one withdrawn F requirement
- **THEN** the totals row counts two requirements, and the output ends with `Excluded from this document: 1 (withdrawn: 1).`

#### Scenario: Trace fallback without trace.csv
- **WHEN** `trace` runs and no `trace/trace.csv` exists next to `requirements.csv`
- **THEN** it prints a notice that the file was not found, and a table row such as `| [R-001](#r-001) | S-02 | none |`

### Requirement: spec-assembler checks an assembled spec
`spec_tool.py check SPEC_MD` SHALL ignore content inside code fences. It MUST report these errors:
- `duplicate-block`: a second `R-nnn` block heading at level 3 to 6.
- `unknown-requirement`: a block whose ID is not in the register.
- `excluded-requirement`: a block for an out-of-scope status.
- `text-drift`: the first paragraph after a block heading does not equal the register Text, compared after whitespace is normalized.
- `missing-requirement`: an in-scope requirement has no block.
- `broken-link`: a `](#anchor)` link matches no heading slug or HTML `id`/`name` anchor.

It MUST also report these warnings:
- `id-column`: a pipe table that has an `ID` header cell.
- `unknown-reference`: a mention of an `R-nnn` ID that is not in the register.

It MUST print findings sorted by line, as text (`--format text`, with a count line) or as a JSON list. `blocks`, `summary` and `trace` MUST always exit 0 on success. `check` MUST exit 1 when a finding exists at or above `--fail-on` (`error` by default, or `warning`), and 0 otherwise. Every subcommand MUST exit 2 when the requirements or spec file is missing, the register lacks the `ID` or `Text` column, or a file cannot be read or parsed.

#### Scenario: Text drift
- **WHEN** the paragraph under `#### R-001` differs from R-001's Text in `requirements.csv`
- **THEN** a `text-drift` error is reported, and `check` exits 1

#### Scenario: No register found
- **WHEN** `summary` runs in a git root that has no `requirements/requirements.csv`, and `--requirements` is not given
- **THEN** it writes `spec_tool.py: requirements/requirements.csv not found; pass --requirements` to stderr and exits 2

### Requirement: state-model diagram is parsed from a stateDiagram block
`check_states.py` SHALL read the Nth fenced `mermaid` block that starts with `stateDiagram` (`--block N`, default 1). When the file has no fenced block, it MUST read the whole file as raw Mermaid, for example a `.mmd` file. It MUST skip front matter, comments, notes and style or class lines. It MUST read each transition as `From --> To : event [guard] / action`, with `[*]` as the initial and final pseudo-state. It MUST read state declarations (`state X`, `state "Label" as X`) and `X : description` lines. The script MUST exit 2, with the line number, on any of these:
- Composite states (`{`, `}`).
- Concurrency (`--`).
- `<<choice>>`, `<<fork>>` or `<<join>>` pseudo-states.
- Extra text after a state declaration.
- An unparseable transition or line.

It MUST also exit 2 when no stateDiagram block exists, when `--block` is out of range, or when the file cannot be read.

#### Scenario: Unsupported composite state
- **WHEN** the diagram contains `state Active {`
- **THEN** the script writes `unsupported construct` to stderr and exits 2

#### Scenario: Raw mmd file
- **WHEN** the file is a `.mmd` file whose first significant line is `stateDiagram-v2`
- **THEN** the file is parsed as the diagram, and no matrix is looked for

### Requirement: state-model reachability, dead ends and matrix gaps are reported
`check_states.py` SHALL report these findings:
- `no-initial-state`: there is no `[*] --> State` transition.
- `unreachable-state`: a state cannot be reached from the initial states. Only checked when an initial state exists.
- `dead-end`: a state is neither final (no `State --> [*]`) nor has a transition to another state. A self-loop does not count as a way out.
- `multiple-self-transitions`: a state has more than one self-transition.
- `ambiguous-transition`: a state has more than one transition on one event, and the guards are missing or not distinct.

In a Markdown file, the script MUST look for the state x event matrix: the first pipe table outside fences whose first header cell contains both `state` and `event`. When events exist but no matrix is found, it MUST report `no-matrix`. It MUST check each state x event pair, where the events are those of the diagram plus the matrix columns, and report these findings:
- `matrix-gap`: no transition, and the cell is empty, `?`, a dash, `n/a` or `TBD`.
- `matrix-mismatch`: the cell names a transition the diagram lacks, the cell contradicts the diagram, or the cell's targets differ from the diagram's targets.
- `matrix-unclear-cell`: the cell is not `→ Target`/`-> Target`, `ignored` or `impossible`.
- `guard-without-else`: every transition on the pair is guarded, with no `[else]` transition and no `else` in the cell.
- `matrix-unknown-state`: a matrix row is not a diagram state or state label.

When there is no matrix, the script MUST report a `matrix-gap` for every pair that has no transition.

#### Scenario: Dead end
- **WHEN** state `Expired` has only a self-transition and no `Expired --> [*]`
- **THEN** a `dead-end` finding is reported for `Expired`

#### Scenario: Gap in the matrix
- **WHEN** the matrix cell for state `Active` and event `redeem` is `TBD`, and the diagram has no such transition
- **THEN** a `matrix-gap` finding is reported for `Active x redeem`

### Requirement: state-model output, matrix generation and exit codes
`check_states.py` SHALL print a header line with the counts of states, events and transitions, then one line per finding, then a finding count (`--format text`, the default). With `--format json`, it SHALL print `file`, `states`, `events`, `initial`, `final`, `transitions` and `findings`. `--print-matrix` MUST print a Markdown `State / event` matrix built from the diagram instead of findings, and exit 0. In that matrix, transitions are written as `→ Target [guard]`, guarded cells without an else get `; else TBD`, cells already marked `ignored` or `impossible` are kept, and all other cells are `TBD`. Otherwise, the script MUST exit 0 with no findings and 1 with findings.

#### Scenario: Print matrix keeps explicit cells
- **WHEN** `--print-matrix` runs on a file whose matrix marks one cell `ignored`
- **THEN** the printed matrix keeps `ignored` in that cell, shows `TBD` in the cells that have no transition, and the script exits 0

### Requirement: user-story-refiner stories file shape is checked
`check_stories.py` SHALL check one or more stories files. Each story is a `## R-nnn: <Title>` section that runs to the next `## ` heading. A file with no story section MUST produce a `no-stories` error. It MUST report these errors for each story:
- `story-missing` or `story-template`: there is no `**Story:**` line, or the line does not match `As a <role>, I want <goal>, so that <benefit>.`.
- `paste-block`: missing or mismatched `<!-- paste-start R-nnn -->` / `<!-- paste-end R-nnn -->` markers.
- `paste-format`: a table or heading inside the paste block.
- `ac-label`: a malformed criterion label. The valid form is `**R-nnn.ACn: <name>** _(happy path|alternative|unwanted behavior|withdrawn)_`.
- `ac-missing`: the story has no criteria.
- `unwanted-missing`: no criterion is tagged `unwanted behavior`.
- `ac-prefix`: a criterion ID belongs to another story.
- `ac-duplicate`: a criterion ID is used twice anywhere in the file.
- `ac-gwt`: a criterion that is not withdrawn lacks at least one Given, exactly one When and at least one Then, in that order.
- `flag-route`: an `untestable` flag does not mention `testability-check`.
- `invest-table`: no `Criterion | Result` table, rows other than Independent, Negotiable, Valuable, Estimable, Small and Testable in that order, or a result other than `pass` or `fail`.
- `dor-table`: no or an empty `Item | Result` table, or a result other than `pass`, `fail` or `n/a`.

It MUST report these warnings:
- `role-generic`: a generic role such as `user` or `system`.
- `benefit-restates-goal`: the benefit restates the goal.
- `id-column`: a table whose first header cell is `ID`.

The `ac-label` error message lists only three kinds and omits `withdrawn`, which the pattern accepts. The code does not say whether this difference is intended.

#### Scenario: No unwanted-behavior criterion
- **WHEN** a story's criteria are tagged only `happy path` and `alternative`
- **THEN** an `unwanted-missing` error is reported for that story

#### Scenario: Two Whens in one criterion
- **WHEN** a criterion has two `- **When**` steps
- **THEN** an `ac-gwt` error is reported for that criterion

### Requirement: user-story-refiner stories are cross-checked with the register
With `--requirements CSV`, `check_stories.py` SHALL report these errors for each story:
- `csv-missing`: the story ID has no row in the register.
- `csv-type`: the row's Type is not `F`.
- `csv-drift`: the row's Text differs from the story sentence, compared after whitespace is normalized.

The script MUST print findings as `<file>:<line>: <severity> <rule>: <message>` lines with an error and warning count line (`--format text`, the default), or as a JSON list of objects with `rule`, `severity`, `id`, `file`, `line` and `message`. It MUST exit 1 when any finding is at or above `--fail-on` (`error` by default, or `warning`), and 0 otherwise. It MUST exit 2 when a stories file or the requirements CSV cannot be read or decoded.

#### Scenario: Story sentence drifts from the register
- **WHEN** `--requirements requirements/requirements.csv` is given and the story's Text in the register differs from its `**Story:**` sentence
- **THEN** a `csv-drift` error is reported on the sentence line, and the script exits 1

#### Scenario: Warnings fail only on request
- **WHEN** the only finding is a `role-generic` warning
- **THEN** the script exits 0 by default, and exits 1 with `--fail-on warning`

### Requirement: artifact-mining evidence files are checked for uncited capture rows
With `--evidence PATH`, `check_candidates.py` SHALL report an `uncited-capture-row` info finding for every capture row that no register row cites. A capture row is a table row whose first cell is `C`, `W` or `O` followed by digits. It counts as cited when a register row whose Location names that file has the label as its anchor, or names the label as a whole word in Reason. The evidence path and each Location path MUST be compared as POSIX paths relative to `--root`.

#### Scenario: Fact row with no candidate
- **WHEN** the evidence file has capture rows `C1` to `C4` and the register cites `#C1`, `#C2` and `#C4` of that file
- **THEN** one `uncited-capture-row` info finding is reported for `C3`, and the script exits 0

#### Scenario: Episodes merged into one candidate
- **WHEN** a candidate cites `#O2` of the evidence file and its Reason says "also O5"
- **THEN** neither `O2` nor `O5` is reported

#### Scenario: Label in two tables
- **WHEN** `O3` labels a row in the capture table and a row in the debrief table and no candidate cites it
- **THEN** `O3` is reported once

#### Scenario: Candidate of another file
- **WHEN** the only register row with anchor `C2` cites a different evidence file
- **THEN** `C2` of the checked file is reported

### Requirement: artifact-mining evidence paths name files or folders
`--evidence` SHALL be repeatable, and each `PATH` MAY be a file or a directory, relative to `--root` or absolute. A directory MUST stand for its `interview-*.md`, `workshop-*.md` and `observation-*.md` files, not recursively.

#### Scenario: Absolute evidence path
- **WHEN** `--evidence` gives the absolute path of `requirements/elicitation/interview-support-lead.md` under `--root`, and the register cites `requirements/elicitation/interview-support-lead.md#C1`
- **THEN** `C1` is not reported

#### Scenario: Folder of evidence files
- **WHEN** `--evidence requirements/elicitation/` is given and that folder holds an interview file, a workshop file and a `notes.md`
- **THEN** the interview and workshop files are checked, and `notes.md` is not

### Requirement: artifact-mining evidence files never mined or empty are reported
A file with capture rows of which none is cited SHALL get one `unmined-evidence-file` info finding in place of its `uncited-capture-row` findings. A file with no capture row MUST get a `no-capture-rows` info finding. A labeled row whose cells after the label are all empty or placeholders (trimmed text that starts with `{` and ends with `}`) is a template row: it MUST NOT count as a capture row or a labeled row, and the personal-data scan MUST skip it.

#### Scenario: File never mined
- **WHEN** a workshop file has capture rows `W1` to `W6` and no register row cites that file
- **THEN** one `unmined-evidence-file` info finding is reported for the file, and no `uncited-capture-row` finding

#### Scenario: Planned session
- **WHEN** an interview file has an empty capture sheet
- **THEN** one `no-capture-rows` info finding is reported for the file

#### Scenario: Planned session that keeps the template row
- **WHEN** an interview file's capture sheet holds only the template's row `C1`, whose other cells are `{...}` placeholders
- **THEN** one `no-capture-rows` info finding is reported for the file, and no `unmined-evidence-file` finding

### Requirement: artifact-mining evidence files are scanned for unmasked personal data
With `--evidence`, the script SHALL scan every labeled table row of each evidence file and report an `unmasked-personal-data` warning that names the row label, the column header of the cell and the kind found: `email` for an email address, `digits` for a run of eight or more digits with single spaces or hyphens allowed between them, or `nric` for a letter S, T, F, G or M, seven digits and a letter. The finding MUST NOT print the matched text.

#### Scenario: Phone number in a capture row
- **WHEN** capture row `C6` holds "called from 9123 4567" in its Statement column
- **THEN** an `unmasked-personal-data` warning is reported for `C6` with kind `digits` and column `Statement`, the message does not contain the number, and the script exits 0 when there is no error

#### Scenario: Masked row
- **WHEN** a labeled row holds "[name] called from [phone]"
- **THEN** no `unmasked-personal-data` finding is reported for it

#### Scenario: Email address
- **WHEN** record row `T12` holds an email address
- **THEN** an `unmasked-personal-data` warning is reported for `T12` with kind `email`

### Requirement: artifact-mining personal-data scan covers labeled rows only
The scan SHALL NOT read header tables, unlabeled tables, prose lines or Mermaid blocks.

#### Scenario: Email in the participants table
- **WHEN** a workshop file's Participants table, whose rows have no label, holds an email address
- **THEN** no `unmasked-personal-data` finding is reported for it

### Requirement: artifact-mining personal-data scan skips dates, ranges and grouped numbers
Before matching `digits`, the script SHALL remove ISO dates with a year from 1900 to 2099, year ranges such as `2024-2025` (two such years and a hyphen), 24-hour clock ranges such as `0800-2200` (two `HHMM` times up to `2359` and a hyphen), and numbers grouped in thousands by single spaces such as `10 000 000`. A shape counts only where no digit touches it, and a grouped number only where no space and digit come right before or after it.

#### Scenario: ISO date
- **WHEN** a labeled row holds the date `2026-11-04` and no other digits
- **THEN** no `unmasked-personal-data` finding is reported for it

#### Scenario: Year range and clock range
- **WHEN** a labeled row holds "since 2024-2025" and "open 0800-2200"
- **THEN** no `unmasked-personal-data` finding is reported for it

#### Scenario: Grouped thousands
- **WHEN** a labeled row holds "about 10 000 000 points outstanding"
- **THEN** no `unmasked-personal-data` finding is reported for it

### Requirement: artifact-mining personal-data scan still reports digit runs shaped like a range
A run of eight or more digits that is not one of the removed shapes SHALL be reported as `digits`, even when it has the shape of a year range or a clock range.

#### Scenario: Phone number with the shape of a range
- **WHEN** a labeled row holds "call back on 9123-4567"
- **THEN** an `unmasked-personal-data` warning with kind `digits` is reported for it

# requirement-lint Specification

## Purpose
`re-lint check` (module `packages/re-lint/src/re_lint/lint.py`, vendored into skills as `lint_requirements.py`) lints requirement registers for natural-language pitfalls and structural problems and acts as a CI gate. It reads `requirements.csv`, Markdown tables and detail CSVs in a workspace, applies a fixed registry of 15 rules configurable through `schema.json` and command-line flags, and reports findings as text, JSON, GitHub Actions annotations or SARIF with a severity-based exit code. Where `docs/tooling-contract.md` and the code disagree, this spec follows the code.

## Requirements
### Requirement: Default input discovery
With no PATH, the system SHALL lint one workspace folder: `--workspace DIR` if given, else `<repo root>/<schema.workspace>` (default `requirements`). The repo root is the nearest ancestor holding `.git`, else the nearest one holding `requirements/`. The system SHALL read `requirements.csv` as the register, every `.md`/`.markdown` file below the folder as Markdown input, and every other `.csv` below it as a detail register.

#### Scenario: Files the default scan skips
- **WHEN** a file's first path segment below the workspace is `trace`, `views`, `baselines`, `exports`, `changes`, `decisions` or `reviews`, or any segment of its path starts with `.`
- **THEN** the file is not read
- **AND** this code list is wider than `docs/tooling-contract.md`, which names only `changes/`, `decisions/` and `reviews/`

#### Scenario: Historical records are not linted
- **WHEN** the workspace has a clean `requirements.csv` and `changes/CR-001-x.md` and `decisions/RDR-001-x.md` echo older text for R-001
- **THEN** no findings are reported

#### Scenario: Empty workspace
- **WHEN** the workspace has neither `requirements.csv` nor any Markdown file
- **THEN** stderr contains "no requirement register found" and the exit code is 2

#### Scenario: Nested workspace via --workspace
- **WHEN** `--workspace examples/demo/requirements` points at a folder whose register contains a weak word
- **THEN** that folder is linted instead of the root workspace and the exit code is 1
- **AND** a `--workspace` folder that does not exist exits 2

### Requirement: Explicit path inputs
When PATH arguments are given, the system SHALL lint each one by kind: a directory is scanned like a workspace (same skipped folders), a `.csv` file is a register, and a `.md`/`.markdown` file is Markdown input. It SHALL infer the workspace from the first PATH and load the schema from `--schema FILE`, else `<workspace>/schema.json`, else `<repo root>/requirements/schema.json`, else the built-in defaults.

#### Scenario: Unsupported or missing path
- **WHEN** `re-lint check notes.txt` or `re-lint check nope.csv` runs
- **THEN** stderr reports "unsupported file type" or "file not found" and the exit code is 2

#### Scenario: Workspace inference
- **WHEN** a PATH is given
- **THEN** the workspace is the nearest ancestor of the first PATH, up to the repo root, that holds `schema.json` or is named `requirements`, else the default workspace if the path lies inside it, else the path's own folder

#### Scenario: Directory argument
- **WHEN** a directory outside the repo workspace holding a `requirements.csv` with the text `The POS is fast.` is passed as PATH
- **THEN** `missing-obligation` and `weak-word` are reported for it

#### Scenario: Broken or missing schema
- **WHEN** the schema file contains invalid JSON, is not a JSON object, or `--schema` names a missing file
- **THEN** the exit code is 2

### Requirement: CSV register classification
The system SHALL require an `ID` column in a CSV register named `requirements.csv` or passed explicitly, and SHALL exit 2 ("no 'ID' column") when it is missing. Another CSV register SHALL get the register rules only when it has `Text` and at least one of `Type`, `Status`, `Priority` or `Source`. Otherwise, and for every detail CSV from a scan, only its rows with valid requirement IDs SHALL be used, as echoes for `register-drift`.

#### Scenario: Explicit CSV without ID column
- **WHEN** `re-lint check requirements/requirements.csv` runs on a file with header `Name,Text`
- **THEN** stderr contains "no 'ID' column" and the exit code is 2
- **AND** a file with no header and no rows is skipped instead

#### Scenario: Detail CSV is checked for drift only
- **WHEN** `requirements/verification.csv` has columns `ID,Text,Method` and a row for R-001 with stale text
- **THEN** `register-drift` is reported for R-001 in that file and no text rules run on the row

#### Scenario: Unparseable detail CSV
- **WHEN** a detail CSV found by the workspace scan cannot be parsed
- **THEN** a warning is written to stderr and the file is skipped

### Requirement: Markdown table full-versus-text rule sets
The system SHALL use only Markdown tables whose `ID` column holds at least one valid requirement ID. A table whose header has every column in `schema.attributes.required` SHALL get every rule. Any other such table is a view: only the first row for each valid ID SHALL get the text rules. In both kinds, a row whose ID a CSV register defines SHALL be an echo, checked only for `register-drift`.

#### Scenario: Partial view gets text rules only
- **WHEN** a table with columns `ID | Text | Status | Risk` has two R-031 rows (the first reads `The app displays the balance.`), an `R-031.AC1` row and an `R-040 (line 11)` row
- **THEN** the only finding is `missing-obligation` for R-031

#### Scenario: Markdown register gets every rule
- **WHEN** a table with every required column holds two R-001 rows (one with `Priority=high`) and a `REQ9` row with an empty `Source`
- **THEN** the findings are `duplicate-id` R-001, `invalid-enum` R-001, `invalid-id` REQ9 and `missing-attribute` REQ9

#### Scenario: Unparseable Markdown file
- **WHEN** a Markdown file cannot be parsed
- **THEN** the run exits 2 if the file was passed explicitly, and otherwise warns on stderr and skips the file

#### Scenario: Duplicates across Markdown files (undetermined intent)
- **WHEN** the same requirement ID is defined in full-register tables in two different Markdown files
- **THEN** no `duplicate-id` is reported, because the code tracks Markdown duplicates per file
- **AND** a full Markdown row whose ID a CSV register defines is treated as an echo, not a duplicate; whether either behavior is intended is undetermined

### Requirement: Rule registry and stable IDs
The system SHALL define exactly 15 rules, each with a summary, an example that fires and a fix hint, in a fixed order with fixed default severities, and SHALL never rename a rule ID. `--list-rules` SHALL print the registry and exit 0 without reading requirement files. The generated `skills/validation/requirement-linter/references/rules.md` SHALL mirror this registry.

#### Scenario: Text rules and their defaults
- **WHEN** the registry is inspected
- **THEN** the first nine rules are the text rules: `weak-word` (error), `universal-quantifier` (warning), `passive-voice` (warning), `nominalization` (info), `incomplete-condition` (error), `missing-obligation` (error), `future-tense` (warning), `compound-requirement` (warning), `open-tbd` (info)

#### Scenario: Structure rules and their defaults
- **WHEN** the registry is inspected
- **THEN** the last six rules are the structure rules: `duplicate-id` (error), `invalid-id` (error), `missing-attribute` (error), `invalid-enum` (error), `unregistered-source` (warning), `register-drift` (warning)

#### Scenario: List rules
- **WHEN** `re-lint check --list-rules` runs
- **THEN** a table with columns `RULE`, `DEFAULT` and `SUMMARY` lists all 15 rules with their built-in severities (not schema overrides), and the exit code is 0

### Requirement: Wording rules on requirement text
The system SHALL run the text rules on the `Text` cell. Before the wording rules run, it SHALL blank out spans inside backticks, double quotes (straight or curly) or single quotes, so quoted material is not linted. `open-tbd` runs on the unblanked text.

#### Scenario: Weak word reported once per row
- **WHEN** the text `The app shall show the balance quickly.` is linted
- **THEN** exactly one `weak-word` finding with match `quickly` and message `weak word "quickly" has no measurable meaning` is reported

#### Scenario: Universal quantifier in the response
- **WHEN** the text `The POS shall always print a receipt.` is linted
- **THEN** a `universal-quantifier` warning for `always` is reported
- **AND** only the response part after an EARS condition is checked, and `every <interval>` (such as `every 5 minutes`), `at all`, `after all`, `any more`, `any longer`, and `any` after `if`/`whether`/`when`/`without`/`not`/`than`/`hardly`/`no` do not fire

#### Scenario: Passive voice without an actor
- **WHEN** the response part contains a form of `be` plus a past participle, such as `shall be stored`
- **THEN** `passive-voice` fires unless a `by <actor>` follows in the same sentence, the phrase follows `that`/`which`/`who`, it sits in a subordinate clause (`when`, `if`, `once`, ...), or it is a placeholder like `to be confirmed`

#### Scenario: Nominalization
- **WHEN** the text contains `<process noun> of` (such as `validation of` or `the creation of`) or a standalone `processing` not used as a verb
- **THEN** a `nominalization` info finding is reported

### Requirement: Obligation and condition rules
The system SHALL treat `shall`, `should`, `must` and `may` as obligation verbs, but SHALL NOT count `may` after `that`/`which`/`who`/`it`/`they`/`there`/`this`/`these`/`those`, or the month `May` next to a number. It SHALL apply `incomplete-condition`, `missing-obligation` and `future-tense` based on whether these verbs are present and where they appear.

#### Scenario: Condition without a response
- **WHEN** the text starts with `WHEN`, `WHILE`, `WHERE` or `IF` (any case) and the response part has no obligation verb, as in `WHEN the user logs in, the balance`
- **THEN** `incomplete-condition` is reported, and `missing-obligation` is not added on top of it

#### Scenario: Only an all-caps IF requires THEN
- **WHEN** the text starts with an all-caps `IF`, or has a mid-sentence `, IF` clause, with no `THEN`
- **THEN** `incomplete-condition` is reported
- **AND** prose `If the card is declined, the POS shall display an error.` does not fire

#### Scenario: Missing obligation with can
- **WHEN** the text `The member can redeem points.` is linted
- **THEN** `missing-obligation` is reported and its message notes that "can" states an ability, not an obligation

#### Scenario: Future tense
- **WHEN** the text has no obligation verb and uses `will` or `won't`, as in `The system will log every refund.`
- **THEN** one `future-tense` finding is reported, unless the word follows `at`, `the`, `a`, `free`, `good`, `ill`, `his`, `her`, `their` or `own`

### Requirement: Compound requirement rule
The system SHALL report `compound-requirement` when the response part has two or more obligation verbs. It SHALL also report it when a single obligation's sentence uses `and`/`or` to join a second known action verb that is followed by a determiner, unless a conditional or relative word comes between them.

#### Scenario: Two actions under one shall
- **WHEN** the text `The system shall export the file and email the user.` is linted
- **THEN** a `compound-requirement` warning is reported

#### Scenario: Joined objects are not compound
- **WHEN** the text `The system shall display the balance and the points history.` is linted
- **THEN** no `compound-requirement` finding is reported

### Requirement: Story-form and withdrawn rows
The system SHALL skip `missing-obligation`, `future-tense` and `passive-voice` for story-form text (`As a/an/the <role>, I/we want/need/would like/wish/expect ...`, optionally led by `In order to ...,`). For rows whose `Status` is `withdrawn` or `rejected` (case-insensitive), it SHALL skip every text rule and the attribute `open-tbd` check, but still apply the structure rules.

#### Scenario: Story keeps other text rules
- **WHEN** a row's text is `As a member, I want my points to be shown quickly so that I will trust the app.`
- **THEN** the only finding is `weak-word`

#### Scenario: Withdrawn row
- **WHEN** a row with `Status=withdrawn`, `Priority=high` and text `The app is fast.` is linted
- **THEN** the only finding is `invalid-enum`
- **AND** the row is still checked by `invalid-id`, `missing-attribute`, `unregistered-source`, `duplicate-id` and `register-drift`

### Requirement: TBD handling
The system SHALL report `TBD`, `TBC` and `XXX` (case-insensitive whole tokens) and runs of two or more `?` as `open-tbd` at severity info. A placeholder value SHALL NOT trigger `missing-attribute` or `invalid-enum`, so under the default `--fail-on error` a TBD never fails the run.

#### Scenario: Where placeholders are reported
- **WHEN** a full register row has placeholders in `Text` and in other columns
- **THEN** each distinct token in `Text` is reported once, and each column other than `ID` and `Text` reports its first placeholder
- **AND** when the whole `Text` is just a placeholder, only `open-tbd` is reported for it

#### Scenario: TBD fails only with --fail-on info
- **WHEN** a row has text `The app shall show the balance within TBD ms.` and `Priority=TBD`
- **THEN** the default run exits 0, and with `--fail-on info` it exits 1 with exactly two `open-tbd` findings

#### Scenario: TBD attributes are not missing or invalid
- **WHEN** a row has `Priority=TBD`, `Rationale=TBD` and `Source=tbd`
- **THEN** the only findings are `open-tbd` for Priority, Rationale and Source

### Requirement: ID, attribute and enum structure rules
The system SHALL check IDs against the schema's requirement ID pattern: by default the `R-` prefix and at least 3 digits, or `ids.requirement.pattern`/`prefix`/`digits` from the schema. It SHALL report `invalid-id`, `duplicate-id`, `missing-attribute` and `invalid-enum` for register rows and headers that break the pattern, uniqueness, `schema.attributes.required` or `schema.attributes.enums`.

#### Scenario: Invalid IDs
- **WHEN** rows have IDs `REQ12`, `R-01` and `R-001`
- **THEN** `invalid-id` is reported for `REQ12` and `R-01`, while an empty ID is not reported by `invalid-id`

#### Scenario: Duplicate across registers
- **WHEN** two CSV register files passed in one run both define R-001
- **THEN** exactly one `duplicate-id` finding is reported, and its message names the first definition's `file:line`

#### Scenario: Missing attribute in a row or the header
- **WHEN** a row has an empty `Source`, or the register header has no `Rationale` column
- **THEN** `missing-attribute` is reported, for the header case as a file-level finding with match `Rationale`, line 1 and an empty `id`

#### Scenario: Case-only enum mismatch
- **WHEN** a row has `Type=NFR` and `Priority=Must`
- **THEN** `invalid-enum` is reported for both (enum matching is case-sensitive), and the `Must` message contains `did you mean "must"`

### Requirement: Unregistered source detection
For full register rows with a non-empty `Source`, the system SHALL report `unregistered-source` for each cited `S-`, `SH-` or `I-` ID that is missing from its register, but only when that register exists in the workspace. Prefixes SHALL follow the schema's `ids` settings.

#### Scenario: Unknown source and stakeholder
- **WHEN** `sources.csv` lists S-01, `stakeholders.md` lists SH-01, and a row cites `S-19 (SH-04)`
- **THEN** `unregistered-source` findings with matches `S-19` and `SH-04` are reported

#### Scenario: No source register
- **WHEN** neither `sources.csv` nor `stakeholders.md` exists and a row cites `S-19`
- **THEN** no `unregistered-source` finding is reported

#### Scenario: Interview IDs need an elicitation folder
- **WHEN** `sources.csv` exists but `elicitation/` does not, and a row cites `I-02`
- **THEN** no finding is reported
- **AND** once `elicitation/interview-ops.md` mentions `I-01`, only the citation of `I-02` is reported, because interview IDs count as known if they appear in any `.md`, `.csv`, `.txt` or `.markdown` file under the workspace other than the register files

### Requirement: Register drift between echoes and the canonical text
For each echo row with a non-empty `Text`, the system SHALL compare that text with the CSV register text for the same ID. It SHALL report `register-drift`, naming the canonical `file:line`, when the two differ after normalization.

#### Scenario: Normalization
- **WHEN** an echo differs from the canonical text only in whitespace runs, `<br>` tags, `**`/`__` emphasis, surrounding double quotes or a final period, or is a prefix of it that ends in `...` or `…`
- **THEN** no drift is reported

#### Scenario: Stale echoes
- **WHEN** a Markdown story table echoes R-002 as `The POS shall print two receipts.` against the canonical `The POS shall print a receipt.`, and `verification.csv` echoes R-001 with old text and R-002 as `The POS shall print a ...`
- **THEN** drift is reported for R-002 in the Markdown file and for R-001 in `verification.csv`, and nothing else

### Requirement: Rule configuration in schema.json
The system SHALL read rule configuration from the schema's `lint` object. `lint.disable` turns rules off, `lint.severity` overrides severities, `lint.extra_weak_words` extends the weak-word list, and `lint.allow_words` exempts phrases. Lists SHALL also accept comma-separated strings. A `lint` or `lint.severity` that is not an object SHALL exit 2.

#### Scenario: Severity override and off
- **WHEN** the schema sets `lint.severity` to `{"universal-quantifier": "error", "open-tbd": "off"}` and the register has an `always` row and a `TBD` row
- **THEN** the only finding is `universal-quantifier` with severity error
- **AND** `none` and `disabled` also turn a rule off, and any value other than error, warning, info or off (such as `fatal`) exits 2

#### Scenario: Extra and allowed words
- **WHEN** the schema sets `extra_weak_words: ["blazing"]` and `allow_words: ["Flexible Spending Account"]` and the text is `The app shall show a blazing balance for the Flexible Spending Account.`
- **THEN** the only finding is `weak-word` for `blazing`
- **AND** allow words remove matching built-in weak words (case-insensitive) and suppress `weak-word`, `universal-quantifier` and `nominalization` matches that fall entirely inside an allowed phrase

#### Scenario: Unknown rule in schema
- **WHEN** the schema sets `lint.disable: ["not-a-rule"]` on a clean register
- **THEN** stderr warns `unknown rule 'not-a-rule'`, the rule is ignored and the exit code is 0

### Requirement: Command-line rule selection and ID filter
The system SHALL accept `--disable`, `--enable` and `--only-ids`, each repeatable and comma-separated. `--disable` SHALL apply after the schema settings, and `--enable` last, so `--enable` turns back on a rule that the schema or `--disable` switched off. An unknown rule ID on the command line SHALL exit 2 and list the valid rules.

#### Scenario: CLI enable overrides schema disable
- **WHEN** the schema disables `weak-word` and the register contains `quickly`
- **THEN** the default run exits 0, and with `--enable weak-word` it exits 1

#### Scenario: Unknown CLI rule
- **WHEN** `re-lint check --disable weak-words` runs
- **THEN** stderr contains "unknown rule" and the exit code is 2

#### Scenario: Only IDs
- **WHEN** `--only-ids R-001` runs
- **THEN** only findings with `id` R-001 are kept, plus file-level findings such as a missing header column

#### Scenario: Only IDs with an unknown ID
- **WHEN** `--only-ids R-099` runs and R-099 appears in no finding and in no register or Markdown input
- **THEN** stderr warns `--only-ids: R-099 not found` and the exit code is 0
- **AND** detail CSVs are not searched, so an ID that appears only there also triggers the warning

### Requirement: Changed-only filtering with git fallback
With `--changed-only BASE_REF`, the system SHALL keep only findings about rows that contain a line added or changed according to `git diff -U0`. The diff is taken against the merge base of BASE_REF and HEAD, or against BASE_REF when there is no merge base. When git cannot answer for a file, the system SHALL warn and keep every finding for that file.

#### Scenario: Only new or modified rows
- **WHEN** R-002 and R-005 were committed on `main` and an R-006 row with a weak word is added
- **THEN** `--changed-only main` reports only R-006

#### Scenario: Related rows count
- **WHEN** a new first row duplicates an existing committed R-002 row
- **THEN** the `duplicate-id` finding is reported, because a finding counts as changed when its own row or a related row changed (the first definition for `duplicate-id`, the canonical row for `register-drift`)
- **AND** file-level findings count as changed only when their header line changed

#### Scenario: Untracked file
- **WHEN** the register file is not tracked by git
- **THEN** all of its rows count as changed

#### Scenario: Fallback when git cannot answer
- **WHEN** the run is outside a git work tree, the base ref is unknown, git is missing, git times out after 60 seconds, or `git diff` fails
- **THEN** stderr warns `--changed-only: <reason>; checking all rows of <file>` and all findings for that file are kept

### Requirement: Output formats and finding fields
The system SHALL support `--format text` (default), `json`, `github` and `sarif`. Each finding SHALL have `rule`, `severity`, `id`, `file`, `line`, `column`, `match`, `message` and `hint`, sorted by file, line, column and registry order. Text, JSON and GitHub output SHALL report the rows checked (definition plus echo rows) and the files.

#### Scenario: Field values
- **WHEN** a finding is reported
- **THEN** `id` is empty for file-level findings, `file` is relative to the current directory with `/` separators (absolute when it lies outside it), and `column` is the 1-based position of the match in the raw source line, or null when it cannot be located

#### Scenario: Multi-line CSV cell position
- **WHEN** a quoted CSV `Text` spans two physical lines and the weak word is on the second one
- **THEN** the finding's `line` is that physical line (3) and `column` points at the word (11)

#### Scenario: Text format
- **WHEN** row 3 of `requirements/requirements.csv` (R-002) contains `quickly`
- **THEN** the output starts with `requirements/requirements.csv:3: error weak-word R-002: weak word "quickly" has no measurable meaning` and then `    hint: Replace with a measurable criterion or a reference to a defined term`
- **AND** it ends with a summary line such as `re-lint: 1 error, 0 warnings, 0 info in 2 rows (1 file)`, or `re-lint: no findings in 1 row (1 file)` when the run is clean

#### Scenario: JSON format
- **WHEN** `--format json` runs
- **THEN** stdout is an object with `tool`, `version`, `files`, `rows_checked`, `summary` (counts for error, warning and info) and `findings`

#### Scenario: GitHub annotations
- **WHEN** `--format github` runs with one error, one warning and one info finding
- **THEN** the lines start with `::error`, `::warning` and `::notice`, each with `file`, `line` and `title=re-lint <rule>`, and a summary line follows
- **AND** `%`, CR and LF are escaped, and in properties `:` and `,` too

#### Scenario: SARIF
- **WHEN** `--format sarif` runs
- **THEN** stdout is SARIF 2.1.0 whose driver lists all 15 rules with their configured level and enabled state
- **AND** each result carries `ruleId`, `ruleIndex`, a level (`note` for info), a `%SRCROOT%`-relative location with `startColumn` when known, a partial fingerprint, and `requirementId` and `match` properties

### Requirement: Fail threshold and exit codes
The system SHALL exit 1 when any finding has a severity at or above `--fail-on` (`error` by default; `warning` and `info` are also allowed), and 0 otherwise. Usage, schema and parse errors SHALL exit 2, and errors the command raises itself SHALL also print `re-lint: error: <message>` to stderr. A broken output pipe SHALL exit 0.

#### Scenario: Threshold behavior
- **WHEN** the register holds only a warning and an info finding
- **THEN** the default run exits 0 and `--fail-on warning` exits 1
- **AND** with only the info finding, `--fail-on warning` exits 0 and `--fail-on info` exits 1

#### Scenario: Invalid format
- **WHEN** `re-lint check --format xml` runs
- **THEN** argparse rejects it and the exit code is 2

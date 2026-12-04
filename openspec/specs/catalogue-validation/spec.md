# catalogue-validation Specification

## Purpose
`tools/validate_catalogue.py` is a stdlib-only Python CLI that checks every skill under `skills/<stage>/<skill>/` against the rules of `docs/authoring-guide.md`: frontmatter, invocation mode, line budget, section headings, IREB anchor file, assets, examples, eval cases, graders, hand-off names and name uniqueness. It reports findings as errors or warnings in text or JSON, and it generates `docs/catalogue.md` and `docs/pipeline.md` from the frontmatter (or checks that they are up to date). Where the code and the authoring guide disagree, this spec records what the code does.

## Requirements
### Requirement: Skill discovery and resilient per-skill checking
The system SHALL treat every `skills/<dir>/<folder>/SKILL.md` as a skill, ignore stage directories whose name starts with `.`, and ignore folders without a `SKILL.md`. It SHALL record each problem as a finding with severity `error` or `warning` and a code. If a skill's `SKILL.md` cannot be read as UTF-8 or is empty, the system SHALL record a `frontmatter` error and skip that skill's remaining per-skill checks. If the frontmatter block is missing, is not valid YAML, or is not a mapping, the system SHALL record a `frontmatter` error and still run the body and folder checks. Any unexpected exception during one skill's checks SHALL be recorded as an `internal` error on that skill, and the run SHALL continue with the other skills.

#### Scenario: Half-written skill does not stop the run
- **WHEN** one skill has an unclosed frontmatter block and another has a binary `SKILL.md`
- **THEN** both get `frontmatter` errors, every other skill is still checked, and no `internal` error is reported

#### Scenario: Folder without SKILL.md
- **WHEN** `skills/validation/no-skill-md-yet/` holds files but no `SKILL.md`
- **THEN** the folder does not appear in the report

### Requirement: Frontmatter YAML parsing
The system SHALL parse frontmatter, eval `case.yaml` files and settings blocks with PyYAML `safe_load` when PyYAML is importable, and otherwise with a built-in parser for a YAML subset. Setting the environment variable `RE_SKILLS_YAML=builtin` SHALL force the built-in parser. The frontmatter SHALL be the lines between a first line `---` and the next line that is `---` or `...`; a leading BOM SHALL be ignored. The built-in parser SHALL support block mappings and sequences, plain, single-quoted and double-quoted scalars (including multi-line), one-line flow sequences and mappings, and `|`/`>` block scalars with chomping indicators. It SHALL raise an error, reported with a line number, for tab indentation, duplicate keys, anchors, aliases, tags and other `& * ! % @ \`` indicators, an unquoted `: ` inside a plain value, unterminated quotes or flow collections, and unexpected indentation.

#### Scenario: Built-in parser forced
- **WHEN** `RE_SKILLS_YAML=builtin` is set and a description reads `description: Rewrites text: one per line`
- **THEN** the skill gets a `frontmatter` error saying `': '` inside a plain value is not valid YAML

#### Scenario: PyYAML error position
- **WHEN** PyYAML is in use and the frontmatter is invalid YAML
- **THEN** the error message gives the line number in `SKILL.md`, counting the opening `---` as line 1

### Requirement: Allowed frontmatter keys, name, description and license
The system SHALL report a `keys` error for any top-level frontmatter key other than `name`, `description`, `license`, `compatibility`, `disable-model-invocation`, `user-invocable`, `argument-hint` and `metadata`. It SHALL report `name` errors when the name is missing, differs from the folder name, is not kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`), or is longer than 64 characters. It SHALL report `description` errors when the description is missing or blank, longer than 1024 characters, contains XML-like tags (`<...>`), lacks the literal text `Use when`, or lacks the literal text `Not for`; for the last two, the message SHALL quote a near miss (such as "use it when" or "Not meant") when one is found. It SHALL report a `license` error unless `license` is exactly `MIT`. It SHALL report a `keys` error when `argument-hint` is present and is not a string.

#### Scenario: Name differs from folder
- **WHEN** `skills/specification/foo/SKILL.md` declares `name: bar`
- **THEN** a `name` error says the name must equal the folder name `foo`

#### Scenario: Trigger phrasing near miss
- **WHEN** the description says "Use this skill when drafting" but never "Use when"
- **THEN** a `description` error asks for "Use when ..." and quotes the phrase it found

#### Scenario: Placeholder in angle brackets
- **WHEN** the description contains `<role>`
- **THEN** a `description` error tells the author to write `{placeholder}` instead

### Requirement: Compatibility field
The system SHALL report a `compatibility` error when `compatibility` is present but is not a non-empty string, and a `compatibility` warning when it is set but the skill has no `scripts/` folder. The system does NOT check the reverse: a skill with a `scripts/` folder and no `compatibility` key gets no finding, even though the authoring guide asks for the key in that case.

#### Scenario: Compatibility without scripts
- **WHEN** a skill sets `compatibility: Python 3.9+` and has no `scripts/` directory
- **THEN** a `compatibility` warning is reported and no error

#### Scenario: Scripts without compatibility
- **WHEN** a skill has a `scripts/` directory and no `compatibility` key
- **THEN** no `compatibility` finding is reported

### Requirement: Metadata fields and value sets
The system SHALL report a `metadata` error when `metadata` is not a mapping, when any of `stage`, `invocation`, `priority`, `ireb-anchor`, `inputs-from`, `outputs-to`, `work-product` or `version` is missing, when any other metadata key is present, and when a metadata value is not a string or is blank. It SHALL require `priority` to be one of `P0`, `P1`, `P2` and `version` to be a semantic version (`N.N.N` with an optional `-` or `+` suffix). It SHALL report a `stage` error when `metadata.stage` is not one of `foundations`, `scope`, `elicitation`, `specification`, `negotiation`, `validation`, `management`, `integration`, `primitives`, or does not match the folder (`skills/_primitives/` maps to `primitives`); when `stage` is absent or not a string, it SHALL report a `stage` error only if the folder itself is not a stage directory or `_primitives`. It SHALL report an `invocation` error when `metadata.invocation` is not `user`, `model` or `primitive`. It SHALL report an `ireb-anchor` warning when `metadata.ireb-anchor` does not contain the word `Handbook`.

#### Scenario: Unquoted version
- **WHEN** the frontmatter has `version: 1` under `metadata`
- **THEN** a `metadata` error says `metadata.version` must be a string and should be quoted

#### Scenario: Stage does not match folder
- **WHEN** a skill in `skills/specification/` declares `stage: validation`
- **THEN** a `stage` error says the stage does not match the folder `skills/specification/`

### Requirement: Invocation mode consistency
When `metadata.invocation` is valid, the system SHALL check the invocation flags and report `invocation` errors as follows: a `user` skill MUST set `disable-model-invocation: true` and MUST NOT set `user-invocable: false`; a `primitive` MUST set `user-invocable: false` and MUST NOT set `disable-model-invocation: true`; a `model` skill MUST NOT set `disable-model-invocation: true` or `user-invocable: false`. The system SHALL report an `invocation` error when either flag is present but not a boolean, when a primitive is outside `skills/_primitives/`, and when a skill inside `skills/_primitives/` is not a primitive. It SHALL report a `keys` warning when `argument-hint` is set on a skill that is not user-invoked.

#### Scenario: User skill without the disable flag
- **WHEN** a skill has `invocation: user` and omits `disable-model-invocation`
- **THEN** an `invocation` error says user-invoked skills must set `disable-model-invocation: true`

#### Scenario: Primitive in a stage folder
- **WHEN** a skill in `skills/specification/` declares `invocation: primitive`
- **THEN** an `invocation` error says primitives live in `skills/_primitives/`

### Requirement: Line budget per invocation mode
The system SHALL count the lines of the whole `SKILL.md`, frontmatter included and trailing newlines excluded, and SHALL report a `line-budget` error when the count is at or above the budget for the skill's mode: 500 for `user`, 150 for `model` and `primitive`. For a `user` skill under 500 lines, it SHALL report a `line-budget` warning at 250 lines or more. No budget check SHALL run when `metadata.invocation` is missing or invalid.

#### Scenario: Model skill at the limit
- **WHEN** a model-invoked `SKILL.md` has exactly 150 lines
- **THEN** a `line-budget` error says model-invoked skills must stay under 150

#### Scenario: Long user skill
- **WHEN** a user-invoked `SKILL.md` has 300 lines
- **THEN** a `line-budget` warning says to aim for under 250, and no error

### Requirement: Fixed section headings
The system SHALL read Markdown ATX headings from the `SKILL.md` body and ignore any inside fenced code blocks (``` or ~~~). It SHALL report a `headings` warning when there is no level-1 heading. It SHALL report a `headings` error for each missing level-2 section among `When not to use`, `Inputs`, `Outputs`, `Procedure`, `Quality checks`, `Hand-offs` (exact titles), and a `headings` error when the present ones are not in that order. It SHALL report a `headings` warning for each optional section `Non-interactive mode`, `Pitfalls` or `References` that appears before `## Hand-offs`. Other level-2 headings SHALL be allowed anywhere.

#### Scenario: Heading inside a code fence
- **WHEN** `## Procedure` appears only inside a fenced code block
- **THEN** a `headings` error reports `## Procedure` as missing

#### Scenario: Sections out of order
- **WHEN** `## Outputs` comes before `## Inputs`
- **THEN** a `headings` error gives the order found and the required order

### Requirement: IREB anchor reference file
The system SHALL report an `ireb-anchor` error when `references/ireb-anchor.md` does not exist in the skill folder, and when it exists but does not contain the exact text `independent of IREB`. The system does NOT check the file's other content.

#### Scenario: Anchor without the independence statement
- **WHEN** `references/ireb-anchor.md` exists but never says "independent of IREB"
- **THEN** an `ireb-anchor` error is reported

### Requirement: Assets and examples presence
For a skill that is not a primitive (neither `invocation: primitive` nor in `skills/_primitives/`), the system SHALL report an `assets` error when `assets/` is missing or holds no files, and an `examples` error when `examples/` holds fewer than 2 files. Files are counted recursively; hidden paths and `__pycache__` are not counted. The system SHALL NOT require assets or examples for primitives.

#### Scenario: Single example file
- **WHEN** a model-invoked skill's `examples/` holds one file
- **THEN** an `examples` error reports that an input and its expected output are needed (1 file found)

#### Scenario: Primitive without assets
- **WHEN** a primitive has no `assets/`, `examples/` or `evals/`
- **THEN** no `assets`, `examples` or `evals` finding is reported

### Requirement: Eval case count and adversarial case
The system SHALL treat every non-hidden subdirectory of `evals/` as an eval case. For a non-primitive skill, and for a primitive that has at least one case, it SHALL report an `evals` error when there are fewer than 3 cases and an `evals` error when no case folder name starts with `adversarial-`.

#### Scenario: No adversarial case
- **WHEN** a skill has three eval cases, none named `adversarial-*`
- **THEN** an `evals` error asks for a case folder starting with `adversarial-`

### Requirement: Eval case contents and graders
For each eval case, the system SHALL report `eval-case` errors when `prompt.md` is missing, has no `---` settings block, has an invalid or non-mapping settings block, has settings keys other than `tags`, `max_turns`, `timeout_seconds`, `allowed_tools`, or has no prompt text after the block. It SHALL report `eval-case` errors when `case.yaml` is missing, is not valid YAML, is not a mapping, has a `schema_version` that is not the string `"1.1"` (with a hint to quote it when it parsed as the number 1.1), has a `name` that differs from the case folder name, or has a missing or blank `expected_outcome`. It SHALL report a `grader` error when `graders/` holds no `*.md` file, and for each grader file a `grader` error when it lacks a valid settings block, lacks any of `type`, `focus`, `weight`, has a `weight` that is not a number (booleans rejected), or has no statement after the block. The system does NOT check the `NN-<few-words>.md` file name pattern or the values of `type` and `focus`. When the case has a `files/` directory, the system SHALL report an `eval-case` error when `place-files.sh` is missing, a warning on POSIX when it is not executable, and an error when `case.yaml` has no `context.scaffold_script` or names a file that does not exist in the case folder; the code does not check that the named file is `place-files.sh`.

#### Scenario: Numeric schema version
- **WHEN** `case.yaml` has `schema_version: 1.1` unquoted
- **THEN** an `eval-case` error says `schema_version` must be `"1.1"` and suggests quoting it

#### Scenario: Grader without weight
- **WHEN** a grader's settings block has `type` and `focus` but no `weight`
- **THEN** a `grader` error says the settings block is missing `weight`

#### Scenario: Fixture files without scaffold
- **WHEN** a case has `files/` and `place-files.sh` but `case.yaml` has no `context.scaffold_script`
- **THEN** an `eval-case` error says `context.scaffold_script` must name `place-files.sh`

### Requirement: Hand-off resolution
The system SHALL split `metadata.inputs-from` and `metadata.outputs-to` on commas and treat a value that is only `none` (any case) as empty. Each named skill SHALL resolve when it matches the declared name or folder name of any discovered skill, or the referring skill's own folder name. An unresolved name that is listed as planned in `docs/epics.md` SHALL give a `handoff` warning; any other unresolved name SHALL give a `handoff` error. With `--strict-handoffs`, planned names SHALL also give errors. A name is planned when it appears in a table row starting with `` | `name` (user|model|primitive `` or as a space-separated word on a line beginning `_primitives/`. Hand-offs SHALL resolve against the whole catalogue even when `--skill` limits the report.

#### Scenario: Planned and unknown targets
- **WHEN** `outputs-to` names `testability-check`, listed in `docs/epics.md` but not written yet, and `made-up`, listed nowhere
- **THEN** `testability-check` gives a `handoff` warning and `made-up` gives a `handoff` error

#### Scenario: Strict hand-offs
- **WHEN** the same skill is validated with `--strict-handoffs`
- **THEN** both names give `handoff` errors

### Requirement: Name uniqueness
The system SHALL report a `duplicate-name` error on every skill after the first, in discovery order (sorted by path), whose declared name (or folder name when no name is declared) is already used, naming the folder of the first skill that used it.

#### Scenario: Same name in two stages
- **WHEN** `skills/specification/twin/` and `skills/validation/twin/` both declare `name: twin`
- **THEN** the validation copy gets a `duplicate-name` error saying the name is also used by `skills/specification/twin`

### Requirement: Command-line options and exit codes
The system SHALL exit 2 when `skills/` does not exist under the root, when `--skill NAME` matches no skill's folder or declared name (message on stderr), and on argparse usage errors. Otherwise it SHALL exit 1 when any reported skill has an error finding and 0 when none do; `--warn-only` SHALL make it exit 0 whatever the findings. Warnings alone SHALL NOT cause exit 1. `--skill NAME` SHALL validate the whole catalogue and report only the matching skill. `--format text` (default) SHALL print one line per skill (`ok`, `warn` or `FAIL` with error and warning counts), one indented line per finding with errors before warnings, a totals line and an "errors by type" line; `-q`/`--quiet` SHALL omit the `ok` lines. `--format json` SHALL print an object with `skills` (each with `name`, `path` and `findings` of `severity`, `code`, `message`) and `summary` (`errors`, `warnings`, `failed`, `ok`, `error_codes`). A hidden `--root` option SHALL set the repository root (default: the parent of `tools/`).

#### Scenario: Clean catalogue
- **WHEN** every skill passes and `python3 tools/validate_catalogue.py` runs
- **THEN** each skill prints as `ok`, and the exit code is 0

#### Scenario: Errors with warn-only
- **WHEN** a skill has an error and the run uses `--warn-only`
- **THEN** the error is reported and the exit code is 0

#### Scenario: Unknown skill filter
- **WHEN** the run uses `--skill nobody` and no skill is named `nobody`
- **THEN** an error goes to stderr and the exit code is 2

### Requirement: Generated catalogue and pipeline docs
With `--write-docs` or `--check-docs`, the system SHALL generate `docs/catalogue.md` and `docs/pipeline.md` from every skill whose frontmatter parsed, sorted by stage (`foundations` through `integration`, then `primitives`, then unknown stages) and then by folder name, each file starting with the `GENERATED` comment. `catalogue.md` SHALL hold one table row per skill with stage title, a link to its `SKILL.md`, invocation, priority, the first sentence of the description (abbreviations such as `e.g.` do not end a sentence), work product (in backticks when it contains `/` and no space), and IREB anchor; `<` outside code spans and `|` SHALL be escaped; a closing line SHALL count skills by invocation. `pipeline.md` SHALL hold a Mermaid `flowchart LR` with one subgraph per stage, rounded nodes for user-invoked skills and square nodes otherwise, and one deduplicated, sorted edge for each `outputs-to` target and `inputs-from` source that is a catalogued skill other than the skill itself, followed by a skill and hand-off count. `--write-docs` SHALL write only files whose content differs, using `\n` line endings, print `wrote <path>` for each, and exit 0. `--check-docs` SHALL exit 1 and name the stale files when either differs from the generated content, and otherwise print `generated docs are up to date` and exit 0. In both modes the exit code does not depend on validation findings, and `--skill`, `--format`, `-q` and `--warn-only` have no effect. Whether ignoring validation errors here is intended is not stated in the code or tests.

#### Scenario: Stale docs detected
- **WHEN** a skill's `priority` changes after the docs were generated and the run uses `--check-docs`
- **THEN** the output names `docs/catalogue.md` as stale, suggests `--write-docs`, and the exit code is 1

#### Scenario: Pipeline edge declared from both sides
- **WHEN** `requirement-phrasing` lists `requirement-linter` in `outputs-to` and `requirement-linter` lists `requirement-phrasing` in `inputs-from`
- **THEN** `pipeline.md` contains the edge `requirement_phrasing --> requirement_linter` exactly once

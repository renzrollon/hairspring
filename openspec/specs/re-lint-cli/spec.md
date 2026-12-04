# re-lint-cli Specification

## Purpose
The `re-lint` command (entry point `re_lint.cli:main`, also runnable as `python3 -m re_lint`) dispatches to one self-contained command module per subcommand, loading each lazily so a missing or broken module never breaks the others, and normalizes every outcome to a small set of exit codes. Every command reads and writes work products through the shared module `re_lint/reqio.py`, which finds the workspace, loads `schema.json` over built-in defaults, reads CSV, TSV and Markdown pipe tables with source-line provenance, writes canonical CSV, and provides ID patterns. `reqio.py` is also vendored verbatim into skills' `scripts/` folders.

## Requirements
### Requirement: Command table
The system SHALL dispatch exactly the commands in `cli.COMMANDS`, each mapped to a module in the `re_lint` package: `check` -> `lint`, `ids` -> `ids`, `trace` -> `tracing`, `baseline` -> `baseline`, `views` -> `views`, `prioritize` -> `prioritize`, `reqif` -> `reqif_io`, `openspec` -> `openspec`, `issues` -> `issues`. Each command module MUST expose `build_parser()` and `run(args)`; the dispatcher calls `build_parser()`, parses the remaining arguments with it, and returns `run(args)` coerced to an integer, with a falsy return treated as 0.

#### Scenario: Dispatch to a command module
- **WHEN** the user runs `re-lint check --format json` in a workspace whose register has one error-level finding
- **THEN** the `lint` module is loaded and run with the parsed arguments
- **AND** the process exits with the module's return value, 1

#### Scenario: Module returns None
- **WHEN** a command module's `run(args)` returns `None` or `0`
- **THEN** `re-lint` exits 0

### Requirement: Top-level help and version
The system SHALL print the top-level help, with usage `re-lint [-h] [--version] COMMAND [ARGS ...]`, a `commands:` section listing every command name and its one-line help, a pointer to `re-lint COMMAND --help`, and the exit-code legend, to stdout with exit code 0 when the first argument is `-h` or `--help`. When no arguments are given, the system SHALL print the same help to stderr and exit 2. When the first argument is `-V` or `--version`, the system SHALL print `re-lint <version>` (from `re_lint.__version__`) to stdout and exit 0. These options are recognized only as the first argument.

#### Scenario: Help lists every command
- **WHEN** the user runs `re-lint --help`
- **THEN** stdout contains a line beginning with two spaces and the name of each command in the command table
- **AND** stdout contains "Exit codes"
- **AND** the exit code is 0

#### Scenario: No arguments
- **WHEN** the user runs `re-lint` with no arguments
- **THEN** the help, including `commands:`, is written to stderr
- **AND** the exit code is 2

#### Scenario: Version
- **WHEN** the user runs `re-lint --version`
- **THEN** stdout is exactly `re-lint 0.1.0` followed by a newline for package version 0.1.0
- **AND** the exit code is 0

### Requirement: Help subcommand
The system SHALL treat `help` as a pseudo-command: `re-lint help CMD`, where CMD is a known command, SHALL behave exactly as `re-lint CMD --help`; `re-lint help` alone, or followed by an unknown name, SHALL print the top-level help to stdout and exit 0.

#### Scenario: Help for one command
- **WHEN** the user runs `re-lint help ids`
- **THEN** stdout starts with `usage: re-lint ids`

#### Scenario: Help for an unknown name
- **WHEN** the user runs `re-lint help nosuch`
- **THEN** the top-level help is printed to stdout
- **AND** the exit code is 0

### Requirement: Unknown command and misplaced options
The system SHALL reject an unknown first argument with exit code 2 and a message on stderr prefixed `re-lint: error: `. For an unknown command name, the message SHALL name the command, add `did you mean '<name>'?` when `difflib.get_close_matches` finds one close command name, and list all commands. For any first argument starting with `-` other than the help and version options, the message SHALL report the unknown option and tell the user to put options after the command.

#### Scenario: Typo in command name
- **WHEN** the user runs `re-lint chek`
- **THEN** stderr contains `did you mean 'check'`
- **AND** the exit code is 2

#### Scenario: Option before the command
- **WHEN** the user runs `re-lint --format json`
- **THEN** stderr reports the unknown option `--format` and advises `re-lint COMMAND --help`
- **AND** the exit code is 2

### Requirement: Lazy loading and missing or broken modules
The system SHALL import a command's module only when that command is invoked. In the help listing, a command whose module cannot be found SHALL be marked `(not available in this installation)` while the help itself still succeeds. When invoking a command raises `ModuleNotFoundError` for the command's own module, the system SHALL exit 2 with a message saying the command is not available in this installation of `re-lint <version>` and to upgrade or reinstall; when it is raised for a different module, the message SHALL name the missing dependency. Any other exception during import SHALL produce exit 2 with `could not load the '<command>' command: <ExceptionType>: <message>` and a hint to set `RE_LINT_DEBUG=1`, without a traceback, unless `RE_LINT_DEBUG` is set to a non-empty value, in which case the exception is re-raised.

#### Scenario: Missing command module
- **WHEN** a command is mapped to a module that does not exist and the user invokes it
- **THEN** stderr contains `the '<command>' command is not available` and no traceback
- **AND** the exit code is 2
- **AND** `re-lint --help` still succeeds and marks that command as not available in this installation

#### Scenario: Module that raises on import
- **WHEN** loading a command's module raises `RuntimeError("boom")` and `RE_LINT_DEBUG` is unset
- **THEN** stderr contains `could not load the 'broken' command: RuntimeError: boom`
- **AND** the exit code is 2

### Requirement: Program name for command parsers
The system SHALL make each command's usage and help read `re-lint <command>`: while calling the module's `build_parser()` it temporarily sets `sys.argv[0]` to `re-lint <command>` (so subparsers derive the same prog) and restores the original value afterwards, even if `build_parser()` raises, and then sets the returned parser's `prog` to `re-lint <command>`. When `sys.argv` is empty, `sys.argv[0]` is left untouched and only `parser.prog` is set.

#### Scenario: Command help shows the re-lint prog
- **WHEN** the user runs `re-lint check --help`
- **THEN** stdout starts with `usage: re-lint check`
- **AND** the exit code is 0

### Requirement: Exit code normalization
The system SHALL normalize command outcomes as follows: an argparse `SystemExit` during argument parsing returns its integer code (0 for `--help`, 2 for usage errors, 0 when the code is `None`) or 2 when the code is a string; `KeyboardInterrupt` raised by `run` returns 130; `BrokenPipeError` raised by `run` redirects `sys.stdout` to the null device and returns 0; any other `OSError` or `ValueError` raised by `run` returns 2 with `re-lint: error: <command>: <message>` on stderr, unless `RE_LINT_DEBUG` is set to a non-empty value, in which case it is re-raised. Exceptions raised by `build_parser()`, and exception types other than these raised by `run`, are not caught by the dispatcher and propagate.

#### Scenario: Usage error inside a command
- **WHEN** the user runs `re-lint check --fail-on nope`
- **THEN** the exit code is 2

#### Scenario: Output pipe closed early
- **WHEN** a command's output is piped into a consumer that closes the pipe and `run` raises `BrokenPipeError`
- **THEN** the exit code is 0

#### Scenario: File or parse error in a command
- **WHEN** `run` raises `ValueError("bad.csv:3: malformed CSV")` and `RE_LINT_DEBUG` is unset
- **THEN** stderr reads `re-lint: error: <command>: bad.csv:3: malformed CSV`
- **AND** the exit code is 2

### Requirement: Repository root and workspace discovery
The system SHALL find the repository root by walking up from the start path (its parent if the start is a file): the nearest ancestor-or-self containing `.git` wins; failing that, the nearest containing a `requirements/` directory; failing that, the start directory itself. `find_workspace(start, schema)` SHALL return `<root>/<schema.workspace>` (default `requirements`); when no schema is passed it reads the `workspace` value from `<root>/requirements/schema.json`. Note that `reqio` itself does not look for a `schema.json` inside a renamed workspace; the fallback "use `<ws>/schema.json`, else `<repo root>/requirements/schema.json`" is implemented by `workspace_schema` helpers in the `ids` and `lint` command modules, not in `reqio`.

#### Scenario: Custom workspace name from a nested directory
- **WHEN** the repository root has `.git` and `requirements/schema.json` containing `{"workspace": "reqs"}`, and discovery starts in `src/deep`
- **THEN** `find_repo_root` returns the repository root
- **AND** `find_workspace` returns `<root>/reqs`

### Requirement: Schema loading with deep merge
The system SHALL load a schema from the explicit `path` if given, else `<workspace>/schema.json` if a workspace is given, else `<repo root of the current directory>/requirements/schema.json`, and deep-merge it over `DEFAULT_SCHEMA`: nested objects merge key by key, while any non-object value (including lists) from the file replaces the default. A missing file SHALL yield a deep copy of the defaults. Invalid JSON, or JSON whose top level is not an object, SHALL raise `ValueError` naming the file. The returned dict SHALL carry `_path` set to the loaded file path, or the empty string when defaults were used, and `DEFAULT_SCHEMA` itself MUST NOT be mutated.

#### Scenario: Partial override keeps other defaults
- **WHEN** `schema.json` sets `ids.requirement` to `{"prefix": "REQ-", "digits": 4}` and `lint.disable` to `["nominalization"]`
- **THEN** the loaded schema has that requirement ID spec, the default `ids.source` of `{"prefix": "S-", "digits": 2}`, and the default `lint.allow_words` of `[]`
- **AND** `_path` ends with `schema.json`
- **AND** `DEFAULT_SCHEMA` still has requirement prefix `R-`

#### Scenario: Missing and malformed files
- **WHEN** the schema path does not exist
- **THEN** the defaults are returned with `workspace` equal to `requirements`

#### Scenario: Malformed schema file
- **WHEN** the schema file contains `{nope` or `[]`
- **THEN** a `ValueError` is raised

### Requirement: Reading tables from CSV, TSV and Markdown
The system SHALL read tables by file suffix (case-insensitive): `.csv` yields one table, `.tsv` one tab-delimited table, `.md` or `.markdown` every pipe table, and any other suffix SHALL raise `ValueError`. Files are read as UTF-8. For CSV, a leading byte-order mark is removed, header names are stripped, records with only blank cells are skipped, short records are padded with empty strings, cells beyond the header are dropped, an empty file yields a table with no columns, and a `csv.Error` SHALL raise `ValueError` with `<path>:<line>: malformed CSV`. For Markdown, a table is a line starting with `|` followed by a separator row of dashes with optional colons; rows continue while lines start with `|`; header names are stripped of `*`, `_` and backticks; `\|` is a literal pipe; pipes inside backtick code spans do not split cells; tables inside ``` or ~~~ fences are ignored; short rows are padded and extra cells dropped. `read_table(path)` SHALL return the first table that has an `ID` column, else the first table, else an empty table.

#### Scenario: Markdown with code spans, escaped pipes and fences
- **WHEN** a Markdown file has a fenced table, then a table with header `| **ID** | Text |` and a row `| R-001 | uses `a|b` and a \| pipe |`, then a table without an ID column
- **THEN** `read_tables` returns two tables, ignoring the fenced one
- **AND** the first has columns `["ID", "Text"]` and the row's Text is ``uses `a|b` and a | pipe``
- **AND** `read_table` returns that first table

#### Scenario: CSV with BOM, CRLF and a short row
- **WHEN** a CSV file starts with a BOM, uses CRLF endings and has header `ID,Type,Text` and row `R-001,F`
- **THEN** the columns are `["ID", "Type", "Text"]` and the row's Text is the empty string

#### Scenario: Unsupported file type
- **WHEN** `read_tables` is given a `.txt` file
- **THEN** a `ValueError` is raised

### Requirement: Row and table provenance
The system SHALL return rows as `Row`, a `dict` subclass with `file` (source path string), `line` (1-based first physical line) and `end_line` (last physical line, equal to `line` unless a quoted CSV field spans lines), plus `get_str(key)`, which returns the stripped string value or `""` for a missing key or `None`. A `Table` SHALL carry `columns` in read order, `rows`, `file`, and `header_line` (1-based line of the header; Markdown tables record their actual header line, CSV and TSV tables use the default of 1). For TSV, row `line` is computed as record index plus 2 and does not account for multi-line fields or skipped blank records; whether that is intended is not determined from the code.

#### Scenario: Multi-line CSV field
- **WHEN** a CSV file reads `ID,Text`, then `R-001,"first` and `second"`, then a blank line, then `R-002,plain`
- **THEN** R-001 has `line` 2 and `end_line` 3, and R-002 has `line` 5 and `end_line` 5
- **AND** R-001's Text is `first\nsecond` and its `file` is the CSV path

#### Scenario: get_str normalizes values
- **WHEN** a Row holds `{"A": "  x ", "B": None}`
- **THEN** `get_str("A")` is `x`, and `get_str("B")` and `get_str("C")` are empty strings

### Requirement: Reading requirement rows
The system SHALL, in `read_requirements(paths, schema)`, read every table in each given file, skip tables without an `ID` column, and return, in file and row order, the rows whose stripped `ID` matches `id_regex("requirement", schema)` from the start of the string. `requirement_files(workspace)` SHALL list `<ws>/requirements.csv` if it exists, followed by `<ws>/stories/*.md` in sorted order.

#### Scenario: Non-requirement IDs are filtered out
- **WHEN** a CSV has rows with IDs `R-001`, `REQ2` and `S-01`
- **THEN** `read_requirements` returns only the `R-001` row

### Requirement: Canonical CSV writing
The system SHALL write CSV with `write_csv(path, rows, columns)`: create missing parent directories, write a header row of `columns` in the given order, then one record per row taking each column's value (`None` or missing as the empty string, other values via `str`), using LF line endings, minimal quoting, UTF-8 without BOM, and a trailing newline. Keys not in `columns` are not written. `ordered_columns(existing, schema)` SHALL order columns as the schema's `attributes.columns`, then schema-optional columns present in `existing`, then any other columns present in their existing order.

#### Scenario: Quoting and missing values
- **WHEN** `write_csv` writes `{"ID": "R-001", "Text": 'say "hi", then go'}` and `{"ID": "R-002"}` with columns `["ID", "Text"]` to a path in a missing directory
- **THEN** the directory is created and the file bytes are `ID,Text\nR-001,"say ""hi"", then go"\nR-002,\n`

### Requirement: ID patterns
The system SHALL build ID patterns per kind from the schema's `ids` table, falling back to the `DEFAULT_SCHEMA` entry for a kind the schema lacks, and raising `KeyError` for a kind unknown to both. `id_regex(kind, schema)` SHALL compile the kind's custom `pattern` verbatim when set, otherwise `^<escaped prefix>\d{digits,}$` (at least `digits` digits, default 3). `id_prefix_regex` SHALL find IDs inside text with the number in group 1, not preceded by a letter, digit, `_` or `-` and not followed by a letter or digit; `format_id` SHALL zero-pad to `digits`; `parse_id_number` SHALL return the first ID number found in text or `None`.

#### Scenario: Default requirement pattern
- **WHEN** `id_regex("requirement")` is used with the default schema
- **THEN** it matches `R-001` and `R-1234` and does not match `R-01` or `REQ-001`

#### Scenario: Custom pattern and unknown kind
- **WHEN** the schema sets `ids.requirement.pattern` to `^REQ-[A-Z]{2}-\d+$`
- **THEN** `id_regex` matches `REQ-AB-1`
- **AND** `id_regex("bogus")` raises `KeyError`

#### Scenario: Formatting
- **WHEN** `format_id("source", 7)` and `format_id("requirement", 1234)` are called with defaults
- **THEN** they return `S-07` and `R-1234`

### Requirement: Requirement IDs in free text
The system SHALL provide `ID_IN_TEXT`, a fixed regex (independent of the schema's requirement prefix) that finds requirement IDs of the form `R-` plus at least three digits in free text, capturing the ID without any `.AC<n>` acceptance-criterion suffix, and rejecting matches preceded by a letter, digit, `_` or `-` or followed by a letter or digit.

#### Scenario: IDs in a commit message
- **WHEN** `ID_IN_TEXT.findall` runs on `feat: export (R-041); see R-012.AC2, not CR-013 or PR-12`
- **THEN** it returns `["R-041", "R-012"]`

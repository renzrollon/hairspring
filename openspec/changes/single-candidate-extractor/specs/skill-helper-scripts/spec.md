# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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

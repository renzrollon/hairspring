# prioritization Specification

## Purpose
`re-lint prioritize` (vendored into skills as `scripts/prioritize.py`) ranks a set of items from a CSV or Markdown table using either Wiegers' weighted benefit/penalty/cost/risk method or WSJF. It prints a ranked table, optionally writes a scored CSV, and flags near-ties so nobody over-reads small score differences. This spec records the behavior implemented in `packages/re-lint/src/re_lint/prioritize.py` and covered by `packages/re-lint/tests/test_prioritize.py`.

## Requirements
### Requirement: Item input files
The system SHALL read the items from the single positional `ITEMS.csv` argument, accepting `.csv`, `.tsv`, `.md` and `.markdown` files. For a Markdown file with several pipe tables, the system SHALL use the first table whose header contains a column named exactly `ID`, or the first table when none does. The system SHALL exit with code 2 when the file does not exist, has an unsupported extension, cannot be decoded as UTF-8, has no header, or holds no items other than a Weights row.

#### Scenario: Markdown table input
- **WHEN** the input is `items.md` holding a pipe table with columns `ID | Benefit | Penalty | Cost | Risk` and rows `R-1` (2, 2, 2, 2) and `R-2` (4, 4, 2, 2)
- **THEN** the items are scored and ranked with `R-2` first and `R-1` second

#### Scenario: Missing or empty file
- **WHEN** the input path does not exist, or the file is empty
- **THEN** the command prints an `error:` line on stderr (`not found` or `is empty`) and exits with code 2

### Requirement: Column name normalization
The system SHALL match input headers to fields case-insensitively after removing every character that is not a letter or digit (so `Business Value`, `business_value`, `Job-Size` and `BusinessValue` match). The system SHALL accept these aliases: ID: `id`, `itemid`, `requirementid`, `requirement`, `key`; Title (optional): `title`, `name`, `item`, `feature`, `summary`; Wiegers: `benefit`/`relativebenefit`, `penalty`/`relativepenalty`, `cost`/`relativecost`, `risk`/`relativerisk`; WSJF: `businessvalue`/`userbusinessvalue`/`ubv`/`bv`, `timecriticality`/`tc`, `riskreduction`/`rroe`/`rr` and two spelled-out risk-reduction-and-opportunity-enablement forms, `jobsize`/`size`/`js`. Each header SHALL map to at most one field. When the ID column or any criterion column of the selected method is missing, the system SHALL exit with code 2 and name the missing columns, the headers found and the accepted spellings.

#### Scenario: Spelled-out WSJF headers
- **WHEN** a WSJF input has headers `id,title,Business Value,time_criticality,RR|OE,Job-Size`
- **THEN** every column is recognized and the items are scored

#### Scenario: Missing criterion columns
- **WHEN** a Wiegers input has only `ID,Title,Benefit,Penalty`
- **THEN** stderr contains `missing column(s) for wiegers: Cost, Risk` and the exit code is 2

#### Scenario: Missing ID column
- **WHEN** the input has `Title,Benefit,Penalty,Cost,Risk` and no ID alias
- **THEN** stderr contains `missing column(s) for wiegers: ID` and the exit code is 2

### Requirement: Criterion value validation
The system SHALL require every criterion cell of every item to be a finite, non-negative number. A decimal comma (`3,5`) and the Unicode minus sign SHALL be accepted when parsing. The system SHALL exit with code 2, naming the item ID, line and column, when a cell is empty, non-numeric or negative, when an item's ID is empty, when a Wiegers `Cost` is 0, or when a WSJF `JobSize` is 0. The system SHALL only warn on stderr, and continue, when an ID appears twice or when a Wiegers criterion is outside the 1-9 relative scale.

#### Scenario: Non-numeric score
- **WHEN** item `R-1` on line 2 has `Benefit` = `high`
- **THEN** stderr contains `R-1 (line 2): Benefit 'high' is not a number` and the exit code is 2

#### Scenario: Zero divisor
- **WHEN** a Wiegers item has `Cost` = 0, or a WSJF item has `JobSize` = 0
- **THEN** stderr says the column `must be greater than 0` and the exit code is 2

#### Scenario: Warnings do not stop the run
- **WHEN** two rows share ID `R-1` and one has `Benefit` = 20
- **THEN** stderr contains `appears twice` and `outside the usual 1-9`, and the exit code is 0

### Requirement: Wiegers scoring
When `--method wiegers` is selected (the default), the system SHALL compute each item's value as `benefit*wb + penalty*wp`, convert value, cost and risk into each item's percentage share of its column total over all items, and score each item as `value% / (cost%*wc + risk%*wr)`. The default weights SHALL be benefit 2, penalty 1, cost 1, risk 0.5. When the risk column totals 0, risk% SHALL be 0 for every item. The system SHALL exit with code 2 when the weighted values sum to 0, or when an item's denominator is 0 or less (for example, cost and risk weights both 0). Scores are relative to the item set, so adding or removing an item changes every score.

#### Scenario: Hand-calculated scores
- **WHEN** items `R-040` (5, 3, 2, 1), `R-041` (9, 7, 5, 3) and `R-042` (1, 1, 1, 1) are scored with default weights
- **THEN** each score equals `(value/41*100) / (cost/8*100 + 0.5*risk/5*100)`, `R-040` ranks first with score `0.906`, and the Markdown output states `benefit=2, penalty=1, cost=1, risk=0.5`

#### Scenario: Value sum is zero
- **WHEN** every item has Benefit 0 and Penalty 0
- **THEN** stderr contains `sum to 0` and the exit code is 2

#### Scenario: Both divisor weights zero
- **WHEN** `--weights cost=0,risk=0` is given
- **THEN** stderr contains `divide by zero` and the exit code is 2

### Requirement: WSJF scoring
When `--method wsjf` is selected, the system SHALL score each item as `(business_value*w1 + time_criticality*w2 + risk_reduction*w3) / (job_size*w4)`, with all four weights defaulting to 1. The system SHALL exit with code 2 when the `job_size` weight is 0.

#### Scenario: WSJF scores
- **WHEN** WSJF items have business values 300, 290, 276 and 180, each with time criticality 10, risk reduction 10 and job size 100
- **THEN** their scores are `3.20`, `3.10`, `2.96` and `2.00`

### Requirement: Weights from a Weights row and from --weights
The system SHALL treat a row whose ID is `Weights` or `Weight` (case-insensitive) as a weights row, not as an item: each non-empty criterion cell in it replaces that weight's default, and is validated like an item value (exit 2 when non-numeric or negative). The `--weights` option SHALL take `key=value` pairs separated by `,` or `;`, with keys matched to the method's weight names after normalization (case, spaces, `_` and `-` ignored), and SHALL override the defaults and the Weights row key by key. The system SHALL exit with code 2 when a `--weights` part is not `key=value`, names an unknown key, or has a value that is not a number at least 0.

#### Scenario: Weights row equals the same weights on the command line
- **WHEN** the input has a row `Weights,,1,1,1,0` and is scored without `--weights`
- **THEN** the effective weights are benefit 1, penalty 1, cost 1, risk 0, and the scores equal those from `--weights benefit=1,penalty=1,cost=1,risk=0` on the same items without the row

#### Scenario: Flag overrides the row per key
- **WHEN** the same input is scored with `--weights risk=0.5`
- **THEN** risk is 0.5 and benefit stays 1 from the Weights row

#### Scenario: Bad weight specifications
- **WHEN** `--weights value=2` or `--weights benefit` is given for Wiegers
- **THEN** stderr contains `unknown key 'value'` or `is not key=value` respectively and the exit code is 2

### Requirement: Ranking and score rounding
The system SHALL sort items by unrounded score, highest first, keeping input order among equal scores. Items whose unrounded scores are equal (relative tolerance 1e-9) SHALL share a rank, and the next distinct score SHALL take its position number (1, 1, 3). Printed and written scores SHALL be rounded to 3 decimals for Wiegers and 2 decimals for WSJF. The tooling contract states that scores have 3 decimals; the code uses 2 for WSJF, and the code is followed here.

#### Scenario: Equal scores share a rank
- **WHEN** WSJF items `A` and `B` have identical criteria and `C` scores lower
- **THEN** the ranks are `A` 1, `B` 1, `C` 3

#### Scenario: Decimal places by method
- **WHEN** the same command runs with `--method wiegers` and then with `--method wsjf`
- **THEN** Wiegers scores have 3 decimals (`0.906`) and WSJF scores have 2 decimals (`3.20`)

### Requirement: Tie band and Tie flag
The system SHALL accept `--tie-band F` with `0 <= F < 1` (default 0.05), and SHALL exit with code 2 for any other value. Walking the ranked list, two neighbors SHALL be tied when their score difference is at most `F` times the larger absolute score, or when both scores are 0. Ties SHALL chain along the ranking into numbered tie groups, so a group's first and last items can differ by more than the band. Every tied item SHALL get `Tie` = `tie, do not over-interpret`. Items with equal scores are always tied, even with `--tie-band 0`.

#### Scenario: Chained tie group
- **WHEN** WSJF scores are 3.20, 3.10, 2.96 and 2.00 with the default band
- **THEN** the first three items are flagged `tie, do not over-interpret` and form one group (`- R-001, R-002, R-003`), and the fourth is not tied

#### Scenario: Narrower band
- **WHEN** the same items are scored with `--tie-band 0.04`
- **THEN** only the first two items are tied

#### Scenario: Out-of-range band
- **WHEN** `--tie-band 1.5` is given
- **THEN** stderr mentions `--tie-band` and the exit code is 2

### Requirement: Scored CSV output file
When `--out FILE` is given, the system SHALL write a CSV whose columns are the input columns followed by `Score`, `Rank` and `Tie`; an input column whose normalized name already matches one of these SHALL be reused in place instead of appended. Rows SHALL be sorted by rank, with the Weights row (if any) kept first and its `Score`, `Rank` and `Tie` cells empty. The system SHALL print `wrote FILE (N items)` on stderr and SHALL still print the `--format` output on stdout. Re-running on its own output with the same options SHALL reproduce the file byte for byte.

#### Scenario: Output columns
- **WHEN** an input with columns `ID,Title,Benefit,Penalty,Cost,Risk` is scored with `--out priorities.csv`
- **THEN** the file's header is `ID,Title,Benefit,Penalty,Cost,Risk,Score,Rank,Tie` and rows are in rank order

#### Scenario: Weights row is kept at the top
- **WHEN** the input has a Weights row and `--out` is given
- **THEN** the first data row of the file has ID `Weights` and an empty `Score`

#### Scenario: Re-run on its own output
- **WHEN** the command runs on the file it wrote, writing to the same file
- **THEN** the existing `Score`, `Rank` and `Tie` columns are replaced and the file content is unchanged

### Requirement: Stdout formats
The system SHALL print to stdout according to `--format`: `md` (default) prints a `# Prioritization (<method>)` heading, the effective weights, the tie band, a note that scores are relative to the item set, a `| Rank | ID | Title | Score | Tie |` table and, when any item is tied, a `Tie groups` list with one line of comma-separated IDs per group; `csv` prints the same rows and columns as the `--out` file; `json` prints an object with `method`, `weights`, `tie_band` and `items`, each item having `id`, `title`, `score` (rounded number), `rank`, `tie` (boolean) and `tie_group` (group number, or null when not tied). On success the exit code SHALL be 0.

#### Scenario: JSON output
- **WHEN** the command runs with `--format json`
- **THEN** stdout is a JSON object whose `weights` holds the effective weights and whose `items` are in rank order

#### Scenario: CSV on stdout
- **WHEN** the command runs with `--format csv`
- **THEN** stdout is CSV starting with the input header plus `Score,Rank,Tie`

### Requirement: Exit codes
The system SHALL exit with code 0 when the items are scored, and with code 2 for any usage or input error, printing `error: <message>` on stderr. Warnings SHALL not change the exit code. The command SHALL also run as a standalone script (`python3 prioritize.py`) next to a copy of `reqio.py`.

#### Scenario: Input error exits 2
- **WHEN** any of these occurs: a missing column, a non-numeric, empty or negative value, a zero cost or job size, a bad `--weights`, or an out-of-range `--tie-band`
- **THEN** the exit code is 2 and stderr carries the reason

#### Scenario: Standalone script
- **WHEN** `prioritize.py` and `reqio.py` are copied into one folder and `python3 prioritize.py items.csv --format csv` is run
- **THEN** the exit code is 0 and stdout starts with `ID,Title,Benefit`

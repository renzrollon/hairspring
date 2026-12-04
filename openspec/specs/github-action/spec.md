# github-action Specification

## Purpose
`action.yml` at the repository root is a composite GitHub Action that lints requirement registers with `re-lint check` and annotates the pull request, optionally also reporting traceability gaps. It installs `packages/re-lint` from the action's own checkout into a virtual environment, so a workflow needs neither PyPI nor a separate install step (ADR 0004). A copy-paste workflow that uses it lives in `docs/ci/requirements-lint.yml`.

## Requirements
### Requirement: Inputs and defaults
The action SHALL accept these optional inputs with these defaults: `paths` (empty: the workspace registers), `fail-on` (`error`), `format` (`github`), `schema` (empty: `requirements/schema.json`), `changed-only` (empty: all rows) and `trace-gaps` (`"false"`). Inputs MUST reach the shell through `INPUT_*` environment variables, not script interpolation. The action does not validate `format` or `fail-on`; `re-lint check` rejects values outside `text|json|github|sarif` and `error|warning|info`.

#### Scenario: Step with no inputs
- **WHEN** a workflow uses the action with no `with:` block
- **THEN** it runs `re-lint check --format github --fail-on error` with no paths, schema or base ref, and does not run trace commands

### Requirement: Python 3.9+ precondition
The install step SHALL locate `python3`, falling back to `python`. If neither exists, it MUST print `::error title=re-lint::Python 3.9+ is required; add actions/setup-python before this action` and exit 2. If the interpreter is older than 3.9, it MUST print an `::error title=re-lint::` message that includes the found version and exit 2.

#### Scenario: No Python on the runner
- **WHEN** neither `python3` nor `python` is on `PATH`
- **THEN** the step emits the `::error` annotation asking for actions/setup-python and fails with exit code 2

#### Scenario: Old Python
- **WHEN** the interpreter reports a version below 3.9
- **THEN** the step emits `::error title=re-lint::Python 3.9+ is required (found <version>)` and fails with exit code 2

### Requirement: Install from the action checkout into a venv
The install step SHALL create a venv at `${RUNNER_TEMP:-/tmp}/re-lint-venv` (using `bin/`, or `Scripts/` when `bin/python` is not executable) and pip-install `$GITHUB_ACTION_PATH/packages/re-lint` quietly, never a PyPI package. It MUST export the venv binary folder as `RE_LINT_BIN` via `$GITHUB_ENV` and print `re-lint --version`. Under `set -euo pipefail`, any failed command fails the step.

#### Scenario: Successful install
- **WHEN** Python 3.9+ is available
- **THEN** the package from the action's own checkout is installed into the venv, `RE_LINT_BIN` is set for later steps, and the re-lint version is printed

### Requirement: Check argument assembly
The lint step SHALL build the command `re-lint check --format <format> --fail-on <fail-on>`, append `--schema <schema>` when `schema` is non-empty, append `--changed-only <ref>` when `changed-only` is non-empty, and append the `paths` input split on whitespace (spaces or newlines) as separate arguments when it yields any words. Because `paths` is expanded unquoted, shell glob patterns in it MUST be expanded by bash (per the in-file comment), and paths containing spaces cannot be passed.

#### Scenario: Multiline paths and a base ref
- **WHEN** `paths` is `requirements/requirements.csv` and `docs/spec.md` on separate lines, and `changed-only` is `origin/main`
- **THEN** the command is `re-lint check --format github --fail-on error --changed-only origin/main requirements/requirements.csv docs/spec.md`

#### Scenario: Custom schema
- **WHEN** `schema` is `config/schema.json`
- **THEN** `--schema config/schema.json` is passed to `re-lint check`

### Requirement: SARIF mode
When `format` is `sarif`, the lint step SHALL redirect the standard output of `re-lint check` to `re-lint.sarif` in the step's working directory, set the step output `sarif-file=re-lint.sarif` (exposed as the action output `sarif-file`), and print `re-lint: SARIF report written to re-lint.sarif`. The output MUST be set whatever the check's exit status. For any other format, `re-lint check` output SHALL go to the job log and `sarif-file` stays unset.

#### Scenario: SARIF report with findings
- **WHEN** `format` is `sarif` and the register has errors
- **THEN** `re-lint.sarif` holds the report, the `sarif-file` output is `re-lint.sarif`, and the step still fails with the check's exit status

### Requirement: Trace-gaps mode
When `trace-gaps` is exactly `true`, the lint step SHALL, after the check, run `re-lint trace build` and then `re-lint trace gaps --format <gap-format> --fail-on-gaps`, adding `--schema` to both when `schema` is set. The gap format MUST be `github` when `format` is `github` and `text` otherwise. `trace gaps` runs even if `trace build` failed; `paths` and `changed-only` are not passed to either. Any other value (such as `True` or `yes`) skips both.

#### Scenario: Gap annotations on a PR
- **WHEN** `trace-gaps` is `true` and `format` is `github`
- **THEN** the step runs `re-lint trace build` then `re-lint trace gaps --format github --fail-on-gaps`

#### Scenario: Gaps with SARIF lint output
- **WHEN** `trace-gaps` is `true` and `format` is `sarif`
- **THEN** `re-lint trace gaps --format text --fail-on-gaps` prints to the job log

### Requirement: Exit-status combination
The lint step SHALL run without `set -e` (only `set -o pipefail`) so every command runs, and exit with a combined status: the `re-lint check` status; then, if `trace build` fails, 2 when that status was 0 (otherwise unchanged); then the `trace gaps` status when it is larger. The step therefore fails when any command failed, but a `trace build` failure after lint findings is reported as 1, not 2.

#### Scenario: Clean lint, gaps found
- **WHEN** `re-lint check` exits 0, `trace build` succeeds and `trace gaps --fail-on-gaps` exits 1
- **THEN** the step exits 1

#### Scenario: Clean lint, trace build fails
- **WHEN** `re-lint check` exits 0 and `trace build` exits non-zero
- **THEN** the step exits 2 (trace gaps can only return 0, 1 or 2)

#### Scenario: Lint findings only
- **WHEN** `trace-gaps` is `false` and `re-lint check` exits 1
- **THEN** the step exits 1

### Requirement: Composite action metadata
The action SHALL be declared with `runs.using: composite`, consisting of an install step and a lint step (id `check`) that both run in `bash`, and SHALL declare the single output `sarif-file` mapped to `steps.check.outputs.sarif-file`. The documented copy-paste workflow (`docs/ci/requirements-lint.yml`) MUST check out with `fetch-depth: 0` and set `changed-only` to `origin/<base_ref>` on pull requests and empty on pushes.

#### Scenario: Pull request workflow from the docs
- **WHEN** the workflow in `docs/ci/requirements-lint.yml` runs on a pull request
- **THEN** the action lints only rows changed versus `origin/<base branch>` and annotates the diff in `github` format

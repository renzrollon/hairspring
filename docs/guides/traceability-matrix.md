# Guide: `traceability-matrix`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Management | model (the agent starts it when the task matches; you can also name it: "use the traceability-matrix skill") | P0 | `requirements/trace/trace.csv`, `requirements/trace/trace.md`, `requirements/trace/gaps.json` |

Skill definition: [`skills/management/traceability-matrix/SKILL.md`](../../skills/management/traceability-matrix/SKILL.md)

## What it does

It runs the bundled tracer over the repository and builds the trace matrix: source, requirement, decision or ADR, code, test. The tracer reads requirement IDs from the registers, decision records, code annotations, test names and commit messages. The skill writes the coverage counts, a Mermaid graph and a gap report, then sorts the gaps into a short triaged list with draft issues.

## When to use it

- You ask "which requirements have no tests?", "build the trace matrix" or "what covers R-041?".
- A release, audit or design review is coming, or a batch of requirement changes just landed.
- You want a nightly trace job or a release gate in CI.
- You need the conventions for citing requirement IDs in commits and tests.

**Skip it** when one change request needs scoping. The tracer cannot find a test nobody planned either.

| Instead, when... | Use |
| --- | --- |
| You want to scope one change request | [`change-impact`](change-impact.md) |
| A requirement has no verification method yet | [`testability-check`](testability-check.md) |
| You want to push the gaps to a tracker | [`issue-sync`](issue-sync.md) |
| You want to compare versions between releases | [`baseline`](baseline.md) |

## Why use it

- **Links come from the repository.** Every row in `trace.csv` has evidence (`path:line` or a commit hash). Nothing is inferred from file names or guessed.
- **Cheap when IDs are already in commits and tests.** Reconstructing links before an audit costs far more.
- **Gaps are triaged, not just counted.** An `implemented` requirement with no test comes first. A `draft` requirement without a test is informational.
- **Stale citations surface.** Tests or code citing a withdrawn or unknown ID are listed with the evidence line.
- **Nothing is edited to close a gap.** No test, code or requirement `Status` changes without your confirmation.

## How to use it

1. Ask "build the trace matrix and tell me what is missing before the January release", or let the agent start the skill.
2. The agent reads `requirements/schema.json` (`trace` globs). Without it, the defaults apply and the agent says so. It notes code or tests outside the globs.
3. It builds the matrix:

   ```sh
   re-lint trace build
   re-lint trace gaps --format json
   ```

   Extra folders go in with `--code-glob` and `--test-glob`. Never edit `trace.csv` by hand; change the inputs and rebuild.
4. It triages each gap: fix first, real gap, not a test gap, informational, stale citation, or unlinked.
5. If most requirements have no code or test link, it shows the citation convention for your languages (`references/citation-conventions.md`).
6. It ends with the coverage counts, the triaged gaps and a draft issue list, one row per gap.
7. On request, it copies a CI workflow: a nightly run that reports gaps, and a release tag that fails on gaps (`re-lint trace gaps --fail-on-gaps`).

```mermaid
flowchart LR
  S["Source<br/>S-01"] --> R["Requirement<br/>R-041"]
  R --> D["Decision or ADR<br/>RDR-001"]
  R --> C["Code<br/>redeem.py"]
  R --> T["Test<br/>test_r_041"]
  R -.-> G["Gap report"]
  G --> I["Draft issues"]
  I --> IS["issue-sync"]
```

## Example (loyalty-points sample)

**Input.** Prompt: "Build the trace matrix and tell me what is missing before the January release." The register has 8 rows and no `schema.json`, so the default globs apply.

**Coverage from `trace.md`:**

| Measure | Count |
| --- | --- |
| Requirements in scope (not withdrawn or rejected) | 7 |
| ... with code or a commit | 3 |
| ... with a test | 3 |
| Gaps: requirements without tests | 2 |
| Gaps: tests citing unknown or retired IDs | 2 |
| Gaps: agreed or later requirements without an implementation reference | 3 |
| Trace links | 22 |

**Triage (excerpt):**

| Severity | Item | Next step |
| --- | --- | --- |
| real gap | R-003 | Agreed, verification `test`, no test: write the posting test |
| real gap | R-100 | Verification is `inspection`: link the retention evidence in `Links` (owner SH-03 Grace Lim) |
| stale citation | R-022 in `src/loyalty/notify.py:5` and `tests/test_notify.py:4` | R-022 was withdrawn by RDR-002: remove the SMS sender and its test, or confirm with SH-01 |
| stale citation | R-045 in `tests/test_redeem.py:18` | R-045 is not registered: register it with `requirement-phrasing` or fix the ID |

No `implemented` or `verified` requirement lacks a test, so there is no fix-first item. The agent also drafts 5 issues, such as "R-003: no test and no implementation reference (trace gap)", and changes no test, code or status.

Full example: [`skills/management/traceability-matrix/examples/`](../../skills/management/traceability-matrix/examples/)

## What comes next

- [`change-impact`](change-impact.md) reads `trace.csv` when a change request arrives.
- [`issue-sync`](issue-sync.md) files the gap issues.
- [`testability-check`](testability-check.md) for requirements that have no verification method.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) when code or tests cite unregistered IDs, to [`source-inventory`](source-inventory.md) when a requirement has no source, and to [`attribute-schema`](attribute-schema.md) to store extra trace globs in `schema.json`.

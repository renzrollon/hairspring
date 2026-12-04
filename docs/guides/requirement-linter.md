# Guide: `requirement-linter`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Validation | model (the agent starts it when the task matches; you can also say "use the requirement-linter skill") | P0 | Lint report on stdout and the exit code (no file unless you ask) |

Skill definition: [`skills/validation/requirement-linter/SKILL.md`](../../skills/validation/requirement-linter/SKILL.md)

## What it does

It runs the deterministic `re-lint` checks on `requirements/requirements.csv` and on the Markdown requirement tables under `requirements/`. The checks cover weak words, universal quantifiers, passive voice, incomplete EARS conditions, missing obligation verbs, compound requirements, open TBDs, duplicate or invalid IDs, missing attributes, invalid enum values and register drift. The script's exit code is the verdict, and the agent never overrides it. For each finding the agent adds why it matters and a concrete rewrite.

## When to use it

- Requirement rows were written or edited, before you commit them.
- A branch or pull request touches `requirements/`, or the requirements CI check failed.
- You ask: "lint my requirements", "check my requirements", "why did re-lint fail".
- You want the lint gate in GitHub Actions or a pre-commit hook.

**Skip it** when you want to judge whether the set is adequate or complete. The linter finds wording and attribute defects, not missing needs.

| Instead, when... | Use |
| --- | --- |
| You need adequacy, completeness and consistency of the set | [`requirements-review`](requirements-review.md) |
| You want statements rewritten into EARS | [`requirement-phrasing`](requirement-phrasing.md) |
| You need verification methods and measurable criteria | [`testability-check`](testability-check.md) |

## Why use it

- **A script is faster and more reliable than a reader** for weak words, missing actors and broken IDs.
- **The verdict cannot be argued away.** The agent reports the exit code as printed. It never adds `|| true` or edits the script or `schema.json` to make a run pass.
- **Every finding comes with a fix.** Unknown values become `TBD` plus a question for the owner, never an invented number.
- **Only three ways out of a disputed finding:** rephrase the row, add a defined glossary term to `lint.allow_words`, or change the rule level in `lint.severity` or `lint.disable`. The last two are team decisions.
- **It works as a CI gate**, like code lint.

## How to use it

1. From the repo root, run the check. Use the package or the vendored script:

   ```bash
   re-lint check
   python3 <skill-dir>/scripts/lint_requirements.py
   ```

   On a branch or pull request, add `--changed-only origin/main`. For rows you just wrote, add `--only-ids R-020,R-021`. Other flags: `--format json|github|sarif`, `--fail-on warning`, `--disable RULE`, `--enable RULE`, `--list-rules`.
2. Read the exit code: `0` no finding at or above `--fail-on`, `1` findings, `2` usage, schema or parse error. On `2`, fix the cause first.
3. The agent groups findings by requirement ID and writes one row per finding: rule, match, why it matters, suggested rewrite. It edits no requirement.
4. Accept the rewrites you want. They are applied through [`requirement-phrasing`](requirement-phrasing.md) (same ID, `Version` + 1 if present). Then rerun with `--only-ids` on the changed rows.
5. Optional, only when you ask: lasting rule settings go in `requirements/schema.json` under `lint`. The CI gate is `assets/requirements-lint.yml` copied to `.github/workflows/`, and the pre-commit hook is `assets/pre-commit-hook.sh`.

**Without Python:** the agent applies `references/rules.md` by hand and says the result is manual, with no exit code. **In CI or when told not to ask:** it runs, reports and explains, and changes no file.

```mermaid
flowchart TD
  A["Rows written or changed"] --> B["re-lint check"]
  B --> C{"Exit code"}
  C -- "0" --> D["Clean: suggest requirements-review"]
  C -- "2" --> E["Fix schema or usage error, rerun"]
  C -- "1" --> F["Explain each finding<br/>with a rewrite"]
  F --> G["Author accepts rewrites"]
  G --> H["requirement-phrasing applies them"]
  H --> I["Rerun with --only-ids"]
  I --> C
```

## Example (loyalty-points sample)

**Input.** Wei Jie Chua (SH-08), 2026-11-03: "CI went red on my PR. What's wrong with the requirements and how do I fix them?" The register has fourteen rows seeded with one defect of each common kind. No `schema.json`, so default rules apply.

**Result.** Exit `1`: `re-lint: 8 errors, 4 warnings, 2 info in 14 rows (1 file)`. The run fails on the 8 errors. A few of the explained findings:

| ID | Rule | Match | Suggested rewrite |
| --- | --- | --- | --- |
| R-020 | weak-word (error) | quickly | WHEN the member completes login, the customer mobile app shall display the points balance within TBD seconds. (Q2 to SH-01) |
| R-022 | missing-obligation (error), future-tense (warning) | will | WHEN the loyalty service posts points, the loyalty service shall send the member a push notification. |
| R-025 | incomplete-condition (error) | IF | IF the fraud engine places a hold on a purchase, THEN the loyalty service shall keep the points of that purchase in pending state. |
| R-040 (line 11) | duplicate-id (error) | R-040 | Keep R-040 on line 10; give the second row the next free ID from `re-lint ids next`. |
| R-082 | invalid-enum (error) x2 | NFR, high | Type `Q`; Priority `TBD` until SH-01 says `must`, `should`, `could` or `wont`. |
| REQ12 | invalid-id (error) | REQ12 | Allocate the next free `R-` ID. |

R-019 contains "quickly" but is `rejected`, so only structural rules run on it and it passes. The agent changed no file.

Full example: [`skills/validation/requirement-linter/examples/`](../../skills/validation/requirement-linter/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) applies the rewrites you accept. Once lint is clean, run [`requirements-review`](requirements-review.md).
- Feeds back to [`re-ids`](re-ids.md) for duplicate or invalid IDs, [`source-inventory`](source-inventory.md) for unregistered sources, [`glossary`](glossary.md) when an allowed word needs a definition, and [`testability-check`](testability-check.md) on `register-drift` in `verification.csv`.

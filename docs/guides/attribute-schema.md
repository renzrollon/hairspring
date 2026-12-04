# Guide: `attribute-schema`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Management | model (the agent starts it when the task matches; you can also say "use the attribute-schema skill") | P2 | `requirements/schema.json`, `requirements/views/<name>.md` |

Skill definition: [`skills/management/attribute-schema/SKILL.md`](../../skills/management/attribute-schema/SKILL.md)

## What it does

It defines and validates the requirement attributes, enum values and lifecycle states in `requirements/schema.json`. It also generates audience views of the register with `re-lint views`: selective (a row filter), projective (a column subset) and aggregating (group-by counts). Views are written to `requirements/views/<name>.md`. Built-in views are `po`, `architect` and `qa`.

## When to use it

- A team wants a new attribute (component, release, owner, risk), a new status or a lifecycle rule.
- You want a check that rows use only allowed values.
- You want a view for one audience: "show the architect the agreed quality requirements", "what has no verification method", "a finance view of the S-05 requirements".
- Before `spec-assembler` needs attribute views.

**Skip it** for first-time repository setup, ID allocation, wording checks and tracker status mapping.

| Instead, when... | Use |
| --- | --- |
| You set up a new repository | [`re-setup`](re-setup.md) |
| You allocate IDs or fill attributes on new rows | [`re-ids`](re-ids.md) |
| You check requirement wording | [`requirement-linter`](requirement-linter.md) |
| You map Jira, GitHub or Azure DevOps statuses | [`issue-sync`](issue-sync.md) (`issues.status_map`) |
| You freeze and compare versions of the set | [`baseline`](baseline.md) |

## Why use it

- **A small, consistent attribute set.** New attributes go in as optional, and become required only when you ask.
- **One register, one lens per audience.** Nobody keeps a private spreadsheet copy.
- **Safe schema changes.** The skill never removes or renames a value or column that rows use, and never changes an ID prefix or digits once IDs exist. It lists the affected rows and proposes a migration first.
- **Validation is reported, not silently fixed.** Failing rows are listed with `file:line`, and their values change only with the owner.
- **Views are generated, not edited.** Rerun the script instead of changing the output.

## How to use it

1. Describe the need: "Add a Component attribute and give the architects a view." The agent reads `requirements/schema.json` (or copies the default `assets/schema.json` and says so) and the header and enum values of `requirements.csv`.
2. It classifies the request (attribute, enum value, lifecycle, view or validation only) and handles them in that order. Arrays replace the defaults when the schema is merged, so it writes the whole `attributes.optional` array, not only the new entry.
3. It shows the JSON diff. After you confirm, it writes `schema.json`. If you want the new column filled, it proposes a value per row and writes after you confirm. Unknown values are `TBD`.
4. It validates with `re-lint check` (rules `missing-attribute` and `invalid-enum`) and reports failing rows.
5. It defines the view under `schema.json` in `views.<name>`: a `filter`, `columns`, `group_by` and `sort_by`. Any other key makes the script stop.
6. It generates the views:

   ```bash
   re-lint views                       # all views
   re-lint views --view architect      # one or more by name
   re-lint views --list                # show defined views
   python3 <skill-dir>/scripts/views.py --view architect   # same without the package
   ```

   Add `--format csv` for spreadsheet users, or `--out DIR` to change the output folder.
7. It reports the schema keys changed, the validation findings and each view file with its row count.

For a lifecycle change, `attributes.enums.Status` and `lifecycle.transitions` change together, and `withdrawn` has no outgoing transitions.

```mermaid
flowchart TD
  A["Request: attribute, enum,<br/>lifecycle or view"] --> B["Read schema.json<br/>and requirements.csv"]
  B --> C["Change attributes,<br/>enums, lifecycle"]
  C --> D["Show JSON diff"]
  D --> E{"User confirms?"}
  E -- "yes" --> F["Write schema.json"]
  F --> G["re-lint check"]
  G --> H["Define view in schema.json"]
  H --> I["re-lint views"]
  I --> J["requirements/views/name.md"]
```

## Example (loyalty-points sample)

**Input.** Lena Koh (SH-05, security architect), 2026-11-03: "We need to see the agreed quality requirements and constraints per component before the design review: earn, balance, redeem, expiry, admin, platform. Can you add a Component attribute and give us a view?" Wei Jie Chua (SH-08) confirmed the component for each row.

**Steps.**

1. Add `Component` to `attributes.optional` and `attributes.enums` with the six values.
2. Add the `Component` column to `requirements.csv`: R-001 earn, R-041 redeem, R-080 redeem, R-081 earn, R-082 admin, R-100 platform, R-101 platform.
3. Replace the built-in `architect` view with one that filters on `Type` Q or C and `Status` agreed, implemented or verified, groups by `Component`, and sorts by `Component`.
4. `re-lint check` reports 0 errors. `re-lint views --view architect` writes `requirements/views/architect.md`.

**Result:** 4 requirements, counted per component (platform 2, admin 1, earn 1).

| ID | Type | Component | Status | Risk |
| --- | --- | --- | --- | --- |
| R-081 | Q | earn | agreed | high |
| R-082 | Q | admin | agreed | medium |
| R-100 | C | platform | agreed | low |
| R-101 | C | platform | agreed | low |

R-080 (Status `proposed`) and the functional rows are outside the filter.

Full example: [`skills/management/attribute-schema/examples/`](../../skills/management/attribute-schema/examples/)

## What comes next

- [`re-ids`](re-ids.md) and [`requirement-linter`](requirement-linter.md) pick up the new schema on their next run.
- [`spec-assembler`](spec-assembler.md) puts the views into the specification, and [`baseline`](baseline.md) records the new attribute values.
- Feeds back to [`re-setup`](re-setup.md) when the request is really about process facets or work products, and to [`issue-sync`](issue-sync.md) for tracker status mapping.

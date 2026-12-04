# Guide: `change-impact`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Management | user (you start it with `/change-impact`; Claude Code plugin: `/re-skills:change-impact`; Codex: `$change-impact`). Argument hint: `[change request text, ticket or file]` | P0 | `requirements/changes/CR-nnn-<slug>.md` |

Skill definition: [`skills/management/change-impact/SKILL.md`](../../skills/management/change-impact/SKILL.md)

## What it does

It turns a change request into one file a decision-maker can act on. It follows trace links from the affected requirements to impacted requirements, decisions, code, tests and interfaces. It sizes effort and risk relatively (T-shirt sizes with stated assumptions, never invented hours), drafts the request for your change authority, and records the decision. Only after an approved decision does it change the requirement rows: `Version` + 1, the status rule, and a link to the CR.

## When to use it

- A stakeholder asks to change agreed behavior: "raise the limit", "expire after 18 months".
- A contract or regulation changes.
- Someone asks "what does this change touch?".

**Skip it** when the code does not do what an agreed requirement says. That is a defect: fix the code and keep the requirement.

| Instead, when... | Use |
| --- | --- |
| The scope is new and no requirement changes | [`clarifying-questions`](clarifying-questions.md), then [`requirement-phrasing`](requirement-phrasing.md) |
| Two stakeholders want opposite things | [`conflict-to-decision`](conflict-to-decision.md) |
| You want the coverage gaps of the whole repository | [`traceability-matrix`](traceability-matrix.md) |

## Why use it

- **The impact comes from trace links, not memory.** Each impact row carries its evidence: a `trace.csv` link, a `path:line`, or "user". Without a trace matrix the CR says "search only (lower coverage)".
- **Options include "no change".** Option 0 and the request as asked are always listed, so the decision-maker sees what refusing costs.
- **Sizes are relative.** No hours, days or money appear unless the team supplied them. Until the team confirms, sizes are marked "proposed by the agent".
- **The decision comes before the edit.** `requirements.csv` stays untouched until a named person has decided on a date. A rejected or deferred CR changes no requirement.
- **Hidden costs show up.** Terms, vendor interfaces, copy texts and stakeholders to inform are in the impact set, not just code.

## How to use it

1. Run `/change-impact` and paste the request (email, ticket, meeting note) with requester and date.
2. The agent reads `schema.json` (change authority, lifecycle), `requirements.csv` and earlier CRs. If an open CR already covers the request, it updates that one.
3. It quotes the request verbatim, fills a before/after table, and asks only what it cannot find. Unknowns become `TBD` plus an open question.
4. It seeds the affected requirement IDs, then follows the trace:

   ```sh
   re-lint trace impact R-041 --format md
   ```

   If code or tests changed since the last trace, it rebuilds first with `re-lint trace build`.
5. It checks for conflicts (registered with `conflict-detector`, never resolved by the agent), writes the options, sizes them and routes the draft to the change authority: a backlog item for the product owner, or a request to the Change Control Board.
6. It allocates the CR ID (`re-lint ids next --kind change`) and saves `CR-nnn-<slug>.md` as `draft`.
7. You record the decision: option, decider and date. If the decider is not the change authority, the agent flags it.
8. Only for `approved`: the agent shows the before/after diff and updates the rows, runs the linter on them and rebuilds the trace.

```mermaid
flowchart TD
  A["Change request"] --> B["Pin down before and after"]
  B --> C["Seed affected IDs"]
  C --> D["re-lint trace impact"]
  D --> E["Conflict check"]
  E --> F["Options, size, risk"]
  F --> G["Draft for change authority"]
  G --> H{"Decision recorded?"}
  H -- "rejected or deferred" --> I["No requirement changes"]
  H -- "approved" --> J["Update rows: Version +1, CR link"]
  J --> K["Linter, rebuild trace"]
```

## Example (loyalty-points sample)

**Input.** Email from Priya Raman (Marketing manager, SH-07), 2026-11-02: "For the year-end campaign we want members to redeem from 300 points instead of 500 ... Can we have it live by 1 December?" No `schema.json`, so the default change authority applies: product owner Mei Tan (SH-01).

**Impact set (excerpt):**

| # | Item | Kind | Impact | Found by |
| --- | --- | --- | --- | --- |
| 1 | R-041 | requirement | text change | trace |
| 2 | S-01 programme terms, draft v3 | source | update document: the terms state the 500-point minimum | trace |
| 3 | `src/loyalty/redeem.py` | code | re-implement: `MIN_REDEMPTION_POINTS` | trace, search |
| 4 | `tests/test_redeem.py::test_r_041_rejects_below_minimum` | test | new boundary values (299 rejected, 300 accepted) | trace |
| 5 | Customer mobile app, redeem screen copy | interface | update "Redeem from 500 points" | user |
| 7 | Grace Lim (SH-03), Finance | stakeholder | inform: points-liability run-off changes | user |

**Options:**

| Option | What changes | Effort | Risk |
| --- | --- | --- | --- |
| 0 | No change | n/a | low |
| A | R-041 minimum 300, permanent | M (proposed by the agent) | medium: source S-01 must be updated; reopens implemented R-041 |
| B | R-041 keeps 500; new campaign-only rule | M (proposed by the agent) | medium: depends on R-004, still proposed |

**Result.** The agent recommends option A if Finance accepts the liability effect (Q1) and leaves the decision to Mei Tan. Section 8 says `pending`, and `requirements.csv` is unchanged. Open questions include Q3, whether the lower minimum is permanent or campaign-only (owner Priya Raman).

Full example: [`skills/management/change-impact/examples/`](../../skills/management/change-impact/examples/)

## What comes next

- [`conflict-to-decision`](conflict-to-decision.md) when the conflict check found one.
- [`requirement-phrasing`](requirement-phrasing.md) for new or rewritten text, then [`traceability-matrix`](traceability-matrix.md) after applying.
- [`issue-sync`](issue-sync.md) to create the backlog item, and [`baseline`](baseline.md) to cut a baseline once the change ships.
- [`prioritization`](prioritization.md) when the backlog item must be ranked against other work.
- Feeds back to [`traceability-matrix`](traceability-matrix.md) when the impact came from search only, and to [`clarifying-questions`](clarifying-questions.md) with the open questions.

# Guide: `issue-sync`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Integration | user (you start it with `/issue-sync`; Claude Code plugin: `/re-skills:issue-sync`; Codex: `$issue-sync`). Argument hint: `[plan\|push\|pull] --tracker github\|jira\|ado [--ids R-001,R-002]` | P1 | Tracker issues (one per R-ID) and the `Status` column of `requirements/requirements.csv` |

Skill definition: [`skills/integration/issue-sync/SKILL.md`](../../skills/integration/issue-sync/SKILL.md)

## What it does

It keeps exactly one tracker issue per requirement in GitHub Issues, Jira or Azure DevOps. Push creates or updates issues with the R-ID in the title and the text, attributes and trace links in a managed block of the body. Pull refreshes the `Status` column from the board. Ownership is split: the register owns text and attributes, the tracker owns workflow status. Every change is shown as a plan before it is applied, and nothing is deleted on either side.

## When to use it

- You say "push these requirements to Jira", "create GitHub issues for the agreed requirements", or "refresh requirement status from Azure DevOps".
- An agreed set needs tickets.
- The board has moved and the register must show it.

**Skip it** when the stories have no acceptance criteria yet. Tickets copy whatever quality they are given.

| Instead, when... | Use |
| --- | --- |
| You hand a spec to a coding agent | [`to-openspec`](to-openspec.md) |
| You exchange requirements with DOORS, Polarion or Jama | [`reqif-bridge`](reqif-bridge.md) |
| Stories are unrefined or not yet split | [`user-story-refiner`](user-story-refiner.md) |
| An issue discussion changed what an agreed requirement says | [`change-impact`](change-impact.md), then push again |

## Why use it

- **Dry run first.** `plan` needs no network and shows every create, update and status change. Nothing is written without `--apply` after you review it.
- **No overwrites in either direction.** Edits inside the managed block are replaced on the next push, so discuss outside the block or in comments. Status is changed only by pull.
- **No duplicates.** `create-or-match` searches for an issue titled `<ID>: ` before creating one.
- **Guarded status changes.** Pull applies only allowed lifecycle transitions. Conflicts and unmapped statuses are reported with an owner, never guessed.
- **Credentials stay hidden.** The agent checks that variables are set without printing them, and never writes a token anywhere.

## How to use it

1. Run `/issue-sync push --tracker jira`. For GitHub, set `GH_REPO=owner/repo` if the current remote is not the target.
2. The agent checks credentials without showing them: `gh auth status`, or whether each `JIRA_*` or `ADO_*` variable is set.
3. It selects rows. Without `--ids`, push takes the `agreed` rows. `withdrawn`, `rejected` and `deferred` rows are never pushed; a linked issue is listed as `move-on-board` for you to close by hand.
4. Plan, no network:

   ```sh
   re-lint issues plan --tracker jira
   ```

5. Review the plan, answer "yes, apply", and the agent runs push with exactly the plan's IDs:

   ```sh
   re-lint issues push --tracker jira --ids R-040,R-041,R-042,R-085,R-100 --apply
   ```

6. Later, refresh status. The first run is a dry run; exit code 1 means a row needs a person:

   ```sh
   re-lint issues pull --tracker jira
   re-lint issues pull --tracker jira --apply
   ```

7. The agent reports issues created and updated, issues left for you to close, status changes written, and open conflicts with an owner role.

```mermaid
flowchart LR
  CSV["requirements.csv<br/>owns text and attributes"] -- "plan, then push --apply" --> TR["Tracker issues<br/>own workflow status"]
  TR -- "pull --apply: Status only" --> CSV
  CSV -. "managed block<br/>in issue body" .-> TR
  TR -. "needs-person,<br/>conflict" .-> P["You decide"]
```

## Example (loyalty-points sample)

**Day 1, 2026-11-03.** Wei Jie Chua (SH-08) types `/issue-sync push --tracker jira`. R-041 was pushed by hand last week as `LOY-77`. R-044 is withdrawn but has an old card `LOY-78`.

| ID | Action | Issue | Notes |
| --- | --- | --- | --- |
| R-040 | create-or-match | - | no tracker reference in `Links`; push matches a title starting with `R-040: ` first |
| R-041 | update | jira:LOY-77 | refresh title and managed block; tracker owns status |
| R-043 | skip | - | Status=draft; name it in `--ids` to push it |
| R-044 | move-on-board | jira:LOY-78 | withdrawn in the register; close LOY-78 by hand with the reason (RDR-003) |

After "yes, apply": LOY-81 (R-040), LOY-82 (R-042), LOY-83 (R-085) and LOY-84 (R-100) were created and LOY-77 updated. Only `Links` changed in `requirements.csv`.

**Day 8, 2026-11-10.** `/issue-sync pull --tracker jira`:

| ID | Action | Status | Notes |
| --- | --- | --- | --- |
| R-041 | update | agreed -> Done (implemented) | written with `--apply` |
| R-044 | conflict-lifecycle | withdrawn -> In Progress (agreed) | a person decides |
| R-085 | unmapped | agreed -> In Review | 'In Review' is not in `issues.status_map.jira`; add it with `attribute-schema` |

After "apply", R-041 and R-042 become `implemented`. Open: ask Mei Tan (SH-01) whether work on R-044 stops or RDR-003 is revisited.

Full example: [`skills/integration/issue-sync/examples/`](../../skills/integration/issue-sync/examples/)

## What comes next

- [`traceability-matrix`](traceability-matrix.md) to refresh coverage now that issues and status exist.
- [`baseline`](baseline.md) when a pull marks a release's requirements `implemented` or `verified`.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) when an issue shows the text is wrong, [`change-impact`](change-impact.md) when that requirement is already agreed, and [`testability-check`](testability-check.md) when a pull is blocked from `verified` for lack of evidence.

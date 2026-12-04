# Guide: `user-story-refiner`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Specification | user (started by a person) | P0 | `requirements/stories/<epic-slug>.md`, one Type F row per story in `requirements/requirements.csv` |

Skill definition: [`skills/specification/user-story-refiner/SKILL.md`](../../skills/specification/user-story-refiner/SKILL.md)

## What it does

It rewrites or splits user stories into the Cohn template (As a {role}, I want {goal}, so that {benefit}) and proposes vertical slices. It runs an INVEST pass/fail table, writes Given/When/Then acceptance criteria that always include an unwanted-behavior case, and checks the Definition of Ready. The result is a stories file whose sections paste into Jira or GitHub Issues, plus one requirement row per story.

## When to use it

- You say "refine this story", "split this epic", "write acceptance criteria" or "is this story ready?".
- A ticket, epic or backlog item is going to refinement or sprint planning.

Start it yourself with `/user-story-refiner <story, epic, ticket text or file>` (Claude Code plugin: `/re-skills:user-story-refiner`; Codex: `$user-story-refiner`). The argument hint is `[story, epic, ticket text or file]`.

**Skip it** when the input is prose that should become shall-statements, or when you only need quality targets.

| Instead, when... | Use |
| --- | --- |
| Prose, a PRD or interview notes should become shall-statements | [`requirement-phrasing`](requirement-phrasing.md) |
| You need verification methods for a whole requirement set | [`testability-check`](testability-check.md) |
| You need quality targets such as response time or availability | [`quality-requirements`](quality-requirements.md) |
| You want to create or update issues in the tracker | [`issue-sync`](issue-sync.md) |

## Why use it

- **Rework is caught before the sprint.** A story without a real benefit, testable criteria or a sensible size comes back as rework.
- **Slices are vertical.** Each slice reaches an outcome a user can observe. Slices by layer (API, database, screen) are rejected.
- **Unwanted behavior is never forgotten.** Every story has at least one criterion for invalid input, rule violation, system failure or missing permission.
- **Nothing is invented.** An unknown benefit is `so that TBD`. An unknown value is `TBD` with an open question and an owner. Subjective criteria are flagged `untestable` and routed.
- **Quality targets and mandates do not hide in criteria.** They go to a *Not stories* table and on to the skills that own them.

## How to use it

1. Run `/user-story-refiner` with the story, epic or ticket (text, a file or an export).
2. The agent reads `requirements/schema.json` (ID scheme and `definition_of_ready`), glossary, stakeholders and `requirements.csv`.
3. It takes the input apart and sorts out what is not a story: quality targets, mandates, solutions and facts.
4. It asks one batch of at most 7 questions about missing benefits, roles, rule values and scope. It skips what the input answers.
5. It rewrites each story, shows a *Slicing* table (thinnest end-to-end path first) and waits for your confirmation.
6. It writes acceptance criteria `R-nnn.AC1..n`, flags blocked and untestable ones, and fills the INVEST and Definition of Ready tables.
7. It writes the stories file and the rows, runs the linter and `check_stories.py`, and reports.

**Non-interactive runs:** nothing is asked. Unknowns are `TBD` with owners, and existing stories are never withdrawn: proposed withdrawals are listed in the final message.

```mermaid
flowchart TD
  A["Story, epic or ticket"] --> B["Take apart: roles, goals, rules"]
  B --> C["Sort out Not stories: quality, mandates, solutions"]
  C --> D["Question batch, at most 7"]
  D --> E["Cohn template, split into vertical slices"]
  E --> F["Given/When/Then incl. unwanted behavior"]
  F --> G["Flag blocked and untestable criteria"]
  G --> H["INVEST and Definition of Ready"]
  H --> I["Write stories file and requirement rows"]
  I --> J["testability-check, issue-sync"]
```

## Example (loyalty-points sample)

**Input.** Epic LOY-210 "Redeem points at checkout", reported by Mei Tan (SH-01), 2026-10-29. It mixes the member goal, cancel by support, campaign vouchers and "make it fast". Mei Tan answered the question batch on 2026-11-03.

**Slicing (trimmed):**

| Order | Slice | Valuable on its own because |
| --- | --- | --- |
| 1 | R-040 Spend 500 points as an SGD 5 voucher at the till | A member can spend points at the till for the first time |
| 2 | R-042 Cancel an unused voucher | Support resolves voucher complaints without a manual points adjustment |
| 3 | R-041 Choose how many points to turn into a voucher | Members with large balances use more points per visit |
| later | Campaign vouchers | Waits for a spike |

**Not stories:** "Make it fast." is a quality requirement without a target (routed to `/quality-requirements`). "The POS checks the voucher with us." is a constraint from the TillPoint spec v2.1 (S-02).

**One story, with criteria (trimmed):**

> **R-040:** As a member, I want to spend 500 of my posted points as an SGD 5 voucher at the till, so that my points reduce what I pay.

| Criterion | Kind | Flag |
| --- | --- | --- |
| R-040.AC1: given 1,200 posted points, when the member asks for an SGD 5 voucher, then the app shows the voucher and a posted balance of 700 points | happy path | none |
| R-040.AC3: given 300 posted and 400 pending points, when the member asks for a voucher, then the app refuses it | unwanted behavior | none |
| R-040.AC4: when the loyalty service does not answer, then after TBD seconds the POS completes the sale without the discount | unwanted behavior | blocked by Q2 (POS timeout) |
| R-040.AC5: a new cashier completes checkout "without asking for help" | alternative | untestable, routed to `testability-check` |

**Result:** INVEST for R-040 is 5/6 (Testable fails because of AC5). All three stories are *not ready* until open questions are answered. Rows R-040 to R-042 were appended as `draft`.

Full example: [`skills/specification/user-story-refiner/examples/`](../../skills/specification/user-story-refiner/examples/)

## What comes next

- [`testability-check`](testability-check.md) for flagged criteria, [`requirement-linter`](requirement-linter.md) on the new rows, then [`issue-sync`](issue-sync.md) to push the stories to a tracker and [`prioritization`](prioritization.md) to rank them. [`requirements-review`](requirements-review.md) before sprint planning.
- Feeds back to [`clarifying-questions`](clarifying-questions.md) with open questions, [`glossary`](glossary.md) with new roles, [`constraints-register`](constraints-register.md) with mandates found, and [`quality-requirements`](quality-requirements.md) with targets from *Not stories*.

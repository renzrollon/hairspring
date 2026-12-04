# Guide: `testability-check`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Validation | model (the agent starts it when the task matches; you can also say "use the testability-check skill") | P0 | `requirements/verification.csv`, the `Verification` column in `requirements/requirements.csv` |

Skill definition: [`skills/validation/testability-check/SKILL.md`](../../skills/validation/testability-check/SKILL.md)

## What it does

It gives each requirement a verification method (test, inspection, analysis or demonstration), a measurable pass/fail criterion and a first test idea with its level (unit, integration, e2e or manual). It writes them to `requirements/verification.csv`, keyed by R-ID, and sets the `Verification` column in `requirements.csv`. It flags requirements that cannot be verified as written and proposes a measurable form. Unknown targets stay `TBD` with a question for the owner. It never invents a target.

## When to use it

- Requirements were just written or changed.
- Before sprint or test planning, or for a Definition of Ready.
- You ask: "is this testable?", "how would we verify this?", "write acceptance criteria", "test ideas".
- A review reported an unverifiable requirement.

**Skip it** when you need Given/When/Then on user stories, or when the missing piece is the quality target itself.

| Instead, when... | Use |
| --- | --- |
| User stories need Given/When/Then and INVEST | [`user-story-refiner`](user-story-refiner.md) |
| A quality target is missing and must be elicited | [`quality-requirements`](quality-requirements.md) or [`clarifying-questions`](clarifying-questions.md) |
| You want to know which tests already cover a requirement | [`traceability-matrix`](traceability-matrix.md) |
| You want a full quality review of the set | [`requirements-review`](requirements-review.md) |

## Why use it

- **A requirement nobody can verify is a wish.** It cannot be accepted, tested or traced.
- **Targets come from sources only.** A number must appear in the requirement text, a register, or a dated statement by a named person. A fact quoted in a Rationale is context for the question, not a target.
- **`no` rows get a path forward.** The skill proposes a measurable form with `Basis = proposed` and asks the owner the question that would complete it.
- **Test strategy starts from facts.** Counts per method and level, plus the list of rows that cannot be planned yet.
- **No side effects on the requirements.** Only the `Verification` column changes. Text, Status and Version stay as they are.

## How to use it

1. Name the requirements: "How do we verify R-001 to R-102?" The skill starts on its own when requirements were just written. You can also ask for it by name (Claude Code plugin: `/re-skills:testability-check`).
2. The agent reads the workspace, including targets already agreed in `quality-requirements.md` or `constraints.csv`. It keeps existing `verification.csv` rows whose `Text` still matches, and redoes the rest.
3. For each row it sets `Verifiable`: `yes` (pass/fail follows from the text), `tbd` (the form is clear but a target is `TBD`) or `no` (subjective or unbounded as written).
4. It chooses one method and a level, writes the criterion and a first test idea, and proposes a measurable form for `no` rows.
5. In interactive mode it sends the open questions as one batch of at most 7, highest impact first, and records answers with source and date in `Basis`.
6. It shows the table. After you confirm, it writes `verification.csv` and sets `Verification` for `yes` and `tbd` rows. `no` rows stay empty.
7. It runs the linter and confirms there is no `register-drift` or `invalid-enum` finding for the rows it wrote.
8. It ends with counts per method, level and `Verifiable` value, and the list of `no` and `tbd` rows with their questions. Give `verification.csv` to your test strategy.

**Non-interactive runs:** nothing is asked. Both files are written, every unknown stays `TBD` with its question.

```mermaid
flowchart TD
  A["Requirements rows"] --> B{"Verifiable?"}
  B -- "yes" --> C["Method, level, criterion,<br/>test idea"]
  B -- "tbd" --> D["Same, with TBD targets<br/>and a question"]
  B -- "no" --> E["Propose measurable form,<br/>Basis proposed, ask owner"]
  C --> F["Write verification.csv"]
  D --> F
  E --> F
  F --> G["Set Verification column<br/>for yes and tbd rows"]
  G --> H["requirement-linter"]
  H --> I["Summary to test strategy"]
```

## Example (loyalty-points sample)

**Input.** A QA colleague of Daniel Ng, 2026-11-03: "Before planning on Thursday: how do we verify each of these, and which ones can't we test yet?" Eleven rows, non-interactive.

**Result.** 7 `yes`, 3 `tbd`, 1 `no`. Methods: 8 test, 1 inspection, 1 analysis, 1 demonstration. A selection of rows:

| ID | Method | Level | Verifiable | Criterion (shortened) |
| --- | --- | --- | --- | --- |
| R-065 | test | e2e | yes | An adjustment of 5,001 points by agent A stays unposted until a different agent B approves; exactly 5,000 posts without approval; agent A cannot approve their own. |
| R-042 | demonstration | manual | yes | On a TillPoint test till, scanning a valid voucher reduces the open sale total by the voucher value. |
| R-083 | test | e2e | tbd | Under TBD purchase events per minute for TBD minutes, every event sent is stored as a pending transaction (zero lost). |
| R-082 | test | manual | no | Proposed form: in a moderated usability test with TBD first-time members, at least TBD complete TBD task without help within TBD minutes. |

**Open question for R-083** (owner SH-08 Wei Jie Chua): what peak rate must the service accept? Last year's peak was about 9,000 purchases per minute (from the Rationale), so it is context, not a target. **For R-082** (owner SH-01 Mei Tan): which tasks define "intuitive", and what counts as a pass?

R-082 stays without a `Verification` value. The skill suggests [`prototype-brief`](prototype-brief.md) to find the pass criteria with members.

Full example: [`skills/validation/testability-check/examples/`](../../skills/validation/testability-check/examples/)

## What comes next

- A test strategy takes `verification.csv`. Name tests `test_r_nnn_...` so [`traceability-matrix`](traceability-matrix.md) finds them.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) to rewrite `no` rows once their question is answered, to [`quality-requirements`](quality-requirements.md) or [`clarifying-questions`](clarifying-questions.md) for `TBD` targets, and to [`prototype-brief`](prototype-brief.md) when only users can say what passes.

# Guide: `re-interview`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Primitives | primitive (not started by people; other skills call it) | P0 | Answers recorded with source; open questions logged |

Skill definition: [`skills/_primitives/re-interview/SKILL.md`](../../skills/_primitives/re-interview/SKILL.md)

## What it does

It is the questioning method behind every skill that asks people things. It asks one question at a time, or one prioritized batch, with a W-word, a recommended answer and the reason for it. It paraphrases each answer to confirm it, and records it with who answered and when. When nobody can answer, it logs open questions instead of guessing.

## When it runs

You do not start this skill. Skills that need information from a person call it. Examples:

| Skill | Step | Mode |
| --- | --- | --- |
| [`clarifying-questions`](clarifying-questions.md) | Shape each question | batch, at most 7 |
| [`system-context`](system-context.md) | Interview | one at a time, or a batch on request |
| [`re-setup`](re-setup.md) | Ask batch A and batch B | batch, 4 questions each |
| [`stakeholder-map`](stakeholder-map.md) | Ask for what is missing | batch, at most 7 |

Other callers include `interview-guide`, `quality-requirements`, `conflict-to-decision` and `conflict-detector`.

| Instead, when... | Use |
| --- | --- |
| You want to decide which questions a task needs before coding | [`clarifying-questions`](clarifying-questions.md) |
| You want to prepare a live stakeholder interview | [`interview-guide`](interview-guide.md) |

## Why it exists

- **Questions are expensive for the person answering.** A question stays only if a different answer would change a requirement, a boundary, a priority or the design.
- **A recommended answer makes "yes" enough.** A number in a recommended answer must come from the task, the repo or a cited source. Otherwise the line reads "no recommendation: needs a business value".
- **Answers do not get lost.** Each carries a name or role and a date, or an interview ID.
- **No invented answers.** A recommended answer nobody accepted is never recorded as an answer.
- **Consistent order.** Boundary and scope first, then functional behavior, quality, constraints; highest impact first within a group.

## What you will see

1. Questions arrive one at a time. If the calling skill asks for a batch, you get one numbered message of at most 7 questions, grouped Boundary, Functional, Quality, Constraint.
2. Each question has one topic and a W-word. It is closed when the options are known and open when they are not.
3. The agent restates your answer in one sentence using glossary terms, for example "So: exports run asynchronously and the file is kept 7 days. Right?"
4. The confirmed answer is written where the calling skill says, with the source: `Mei Tan (SH-01) 2026-11-03`, `PO 2026-11-03` if only the role is known, or an interview ID such as `I-03`. Replying "ok" to a recommended answer is recorded as your answer.
5. It stops when the remaining questions would not change the work product, or you ask it to stop, and lists what is still open.

**How to influence it.** Reply `ok` or give your own answer per number. Say "don't ask" to switch to non-interactive mode. Keep `requirements/glossary.md` current, because questions and paraphrases use its terms. If a question belongs to someone else, say who.

**Non-interactive runs:** each unanswered question becomes an open question with an owner role, `TBD` goes in the affected field, and the rest of the work continues.

```mermaid
flowchart TD
  A["Open points from the calling skill"] --> B["Filter: would the answer<br/>change anything?"]
  B --> C["Shape: W-word, recommended answer"]
  C --> D["Order: boundary, functional,<br/>quality, constraint"]
  D --> E["Ask one, or one batch"]
  E --> F["Paraphrase to confirm"]
  F --> G["Record with person and date"]
  G --> H["Stop, list open questions"]
```

## Example (loyalty-points sample)

In the sample run for ticket LOY-118 ("Show points after purchase"), the agent could not ask anyone, so the questions were logged with owners (non-interactive). Two rows from `elicitation/questions-*.md`:

| # | Group | Question | Recommended answer | Answer | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Boundary | The ticket asks for an email when points are added, but the notification provider sends only SMS and push. Should we add an email provider, or send push only? | Push only for LOY-118: it needs no new external system | TBD | owner: Mei Tan (SH-01) |
| 6 | Quality | How many seconds after the POS sends the purchase event may it take until the app shows the pending points, at which percentile, during the year-end peak? | No recommendation: needs a business value ("quickly", BRIEF.md:75) | TBD | owner: Mei Tan (SH-01) |

Question 6 shows the number rule: the ticket says "quickly", so no number is invented. In the interactive LOY-131 run, an accepted recommendation was recorded as `Daniel Ng (SH-06) 2026-11-03`, answer `Accepted`.

## What comes next

- Control returns to the calling skill with the recorded answers, for example [`clarifying-questions`](clarifying-questions.md) turning them into requirements.
- Feeds back to [`glossary`](glossary.md) when an answer introduces or redefines a term.

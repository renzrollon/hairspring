# Guide: `clarifying-questions`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | model (the agent starts it when the task matches) | P0 | `requirements/elicitation/questions-<topic>.md`, appended rows in `requirements/requirements.csv` |

Skill definition: [`skills/elicitation/clarifying-questions/SKILL.md`](../../skills/elicitation/clarifying-questions/SKILL.md)

## What it does

Before an agent implements a vague ticket, it finds the few unknowns whose answers would change the design and asks them in one batch: at most 7 questions, grouped Boundary, Functional, Quality and Constraint, each with a recommended answer. It records each answer with the person and date, and turns each answer into a requirement in `requirements/requirements.csv`.

## When to use it

- A ticket or request leaves out who, which data, how much, how fast, which errors or which limits: "add export to CSV", "make it faster", "add notifications", "support SSO".
- You notice the agent is about to guess a requirement.
- You want to be asked first: "ask me first", "grill me", "what's unclear?".

**Skip it** when the task is fully specified, or is a pure refactor, rename, formatting change or dependency bump. The agent then writes one line, "No clarifying questions: {reason}.", and carries on.

| Instead, when... | Use |
| --- | --- |
| You are planning a live conversation with a stakeholder | [`interview-guide`](interview-guide.md) |
| You need a full pass over every quality characteristic | [`quality-requirements`](quality-requirements.md) |
| The statements are known and only need rewording | [`requirement-phrasing`](requirement-phrasing.md) |

## Why use it

- **An agent that guesses ships the guess.** Asking costs one message. Fixing a wrong permission model or data layout later costs a rework.
- **Few questions, ranked by risk.** A question is asked only if two plausible answers would lead to different code, data, interfaces, permissions or tests. Security, personal data, money and irreversible changes come first.
- **Nothing the repo already answers is asked.** The agent reads the code, docs and existing requirements first and lists what it found under *Already answered*.
- **Answers do not get lost in chat.** Each answer becomes a traceable requirement with a named source.
- **Safe defaults while you wait.** Unanswered blocking questions get the most restrictive option, recorded as a labeled assumption.

## How to use it

1. Give the agent the task: "Implement LOY-131." The skill starts on its own when the task is vague. You can also ask for it by name: "use the clarifying-questions skill" (Claude Code plugin: `/re-skills:clarifying-questions`).
2. The agent reads the task, the code it touches and `requirements/` (`schema.json`, `requirements.csv`, `glossary.md`, `context.md` if present).
3. It writes `requirements/elicitation/questions-<topic>.md` with every answer `TBD`, then asks the batch in one message and waits.
4. Reply per number: `ok` to accept the recommended answer, or your own answer. If a question belongs to someone else (security, data protection, finance), the agent names who should answer it.
5. The agent fills in the answers, writes one requirement per answer with `Status=draft`, shows you the rows and appends them to `requirements.csv`.
6. It implements only what the answers and stated assumptions cover, and repeats the assumptions in the PR description.

**Non-interactive runs** (CI, autonomous agents): the questions file is written with every answer `TBD` and an owner, no requirement rows are added, and the agent proceeds only under labeled assumptions.

```mermaid
flowchart TD
  A["Vague task or ticket"] --> B["Read task, code, docs, requirements/"]
  B --> C{"Any unknown that<br/>changes the design?"}
  C -- "no" --> D["Write 'No clarifying questions' and proceed"]
  C -- "yes" --> E["Rank by cost of a wrong guess, keep at most 7"]
  E --> F["Write questions-topic.md, ask one batch"]
  F --> G["User replies: ok or an answer"]
  G --> H["Record answer with person and date"]
  H --> I["One requirement per answer in requirements.csv"]
  I --> J["Implement what is known; label assumptions"]
  J --> K["requirement-linter, testability-check"]
```

## Example (loyalty-points sample)

**Input.** Ticket LOY-131 from Daniel Ng, customer support lead (SH-06): "Support agents need to export a member's points history to CSV so they can send it to members who dispute their balance." Prompt: "Implement LOY-131."

**Already answered, so not asked.** Encoding and delimiter come from `src/admin/exports.py:5-6`. The columns come from R-021. The 24-month limit comes from R-020.

**Part of the questions file after the answers:**

| # | Group | Question | Recommended answer | Answer | Becomes |
| --- | --- | --- | --- | --- | --- |
| 1 | Boundary | Who may run the export? | Support agents and team leads, in the support console only | Accepted | R-030 |
| 3 | Functional | Which period does the export cover? | A range the agent picks within the 24 months | Agent picks, last 3 months preselected; nice to have | R-032 |
| 4 | Quality | How long may the agent wait while the member is on the phone? | No recommendation: needs a business value | "A few seconds"; seconds still open (Q8) | R-033 |
| 5 | Quality | Which personal data may the file contain? | Member ID only, no contact data | TBD | open (blocking), owner Farid Osman (SH-04) |

**Rows appended to `requirements.csv`:**

```csv
R-030,F,The support console shall offer the points-history CSV export only to users with the support agent role or the support team lead role.,Daniel Ng (SH-06) 2026-11-03,must,draft,...
R-033,Q,"WHEN a support agent requests a points-history export of up to 2,000 transactions, the support console shall start the file download within TBD seconds.",Daniel Ng (SH-06) 2026-11-03,TBD,draft,...
```

**Assumption the agent built on:** A1, the export holds the member ID and no name, email or phone number, until SH-04 answers Q5.

Full example: [`skills/elicitation/clarifying-questions/examples/`](../../skills/elicitation/clarifying-questions/examples/)

## What comes next

- [`requirement-linter`](requirement-linter.md) on the new rows, then [`testability-check`](testability-check.md) before writing tests.
- Feeds back to [`quality-requirements`](quality-requirements.md) when quality answers stay vague, [`system-context`](system-context.md) for open boundary questions, [`glossary`](glossary.md) for new terms, and [`conflict-detector`](conflict-detector.md) when an answer contradicts an existing requirement.

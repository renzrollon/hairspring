# Guide: `interview-guide`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | user (you start it with `/interview-guide`; Claude Code plugin: `/re-skills:interview-guide`; Codex: `$interview-guide`). Argument hint: `[role or stakeholder, duration, topic] or [notes file]` | P1 | `requirements/elicitation/interview-<role>.md`, appended rows in `requirements/candidates.csv` |

Skill definition: [`skills/elicitation/interview-guide/SKILL.md`](../../skills/elicitation/interview-guide/SKILL.md)

## What it does

It works in two phases. Phase A prepares a time-boxed interview script for one role: at most three goals, a warm-up, an open-to-closed question funnel, quality probes based on the ISO/IEC 25010 characteristics, constraint probes, a confirmation block and a close, under an interview ID `I-nn`. Phase B turns your notes into a capture sheet and a summary, and appends the F, Q and C rows to `requirements/candidates.csv`.

## When to use it

- You plan to interview a stakeholder: "prepare an interview with the finance controller", "what should I ask the store ops lead?".
- You have interview notes or a transcript to summarize.

**Skip it** for a quick batch of questions before implementing a ticket.

| Instead, when... | Use |
| --- | --- |
| You are about to implement a ticket and need a few answers | [`clarifying-questions`](clarifying-questions.md) |
| Several stakeholders should generate or rank ideas together | [`elicitation-workshop`](elicitation-workshop.md) |
| You want many answers to the same closed questions | [`questionnaire-builder`](questionnaire-builder.md) |
| People cannot describe the work well, or you suspect workarounds | [`observation-protocol`](observation-protocol.md) |

## Why use it

- **An unprepared interview collects mostly functions.** The funnel and the quality probes (3 to 5 characteristics chosen for the role) draw out the quality requirements and constraints that drive the design.
- **You confirm instead of re-asking.** Closed questions cite the R-IDs and CAN-IDs the register already holds.
- **Questions are neutral.** Each asks one thing, does not suggest the answer and asks for needs, not solutions.
- **Notes stay honest.** The capture sheet holds only what the notes say. A vague "instant" stays vague with an open question; no number nobody said is added.
- **A solution idea is kept apart from the need.** It is recorded as `solution` with the need behind it, and does not become a candidate.

## How to use it

1. **Phase A.** Run `/interview-guide customer support lead Daniel Ng, 30 min video call tomorrow, about member lookups and points adjustments`. Missing interviewee, duration, topic or format are asked in one batch. The agent never invents the interviewee's name.
2. The agent reads `stakeholders.md`, `sources.csv`, `context.md`, `glossary.md` and the related requirements and candidates, and allocates the next interview ID.
3. It sets the goals, builds the script with time boxes that add up to the duration, and writes `interview-<role>.md` with `Status=planned`. You edit it.
4. Ask for consent to take notes at the start, then run the interview.
5. **Phase B.** Run `/interview-guide notes for I-03 below` and paste the notes or transcript, or give a notes file.
6. The agent fills the capture sheet (`C1`, `C2`, ...), writes the summary (`S1`, `S2`, ...) with a kind guess and whether the read-back confirmed it, appends candidates with `Technique=interview`, sets `Status=summarized` and lists open questions with owners. Send the summary to the interviewee for confirmation.

**Non-interactive runs:** phase A fills unknown fields with `TBD` and still produces the full script. Phase B writes the capture sheet, summary and candidates directly.

```mermaid
flowchart TD
  A["Role, duration, topic"] --> B["Goals, at most three"]
  B --> C["Funnel: warm-up, open, closed,<br/>quality, constraints, confirm, close"]
  C --> D["interview-role.md, status planned"]
  D --> E["Run the interview"]
  E --> F["Notes or transcript"]
  F --> G["Capture sheet C1, C2, ..."]
  G --> H["Summary S1, S2, ..."]
  H --> I["Candidates in candidates.csv"]
  I --> J["requirement-classifier"]
```

## Example (loyalty-points sample)

**Input (phase A, 2026-11-04).** `/interview-guide customer support lead Daniel Ng, 30 min video call tomorrow, about member lookups and points adjustments`. The skill found SH-06 Daniel Ng in `stakeholders.md`, R-061 (reason code) and R-062 (second approver above 5,000 points) in the register, and the next interview ID, I-03. The interviewer is Wei Jie Chua (SH-08).

**Goals and script (30 minutes):**

| Goal | Feeds |
| --- | --- |
| G1 Settle how agents find a member and a purchase | Lookup candidates; R-020 area |
| G2 Confirm the adjustment rules | R-061, R-062 |
| G3 Find the quality needs of support work | `quality-requirements` input |

| Block | Min |
| --- | --- |
| 1 Warm-up | 3 |
| 2 Open | 9 |
| 3 Narrow and closed | 6 |
| 4 Quality (performance efficiency, interaction capability, security, reliability) | 5 |
| 5 Constraints | 3 |
| 6 Confirm | 3 |
| 7 Close | 1 |

**Phase B (2026-11-05), part of the summary:**

| Ref | Statement | Kind | Confirmed | Candidate |
| --- | --- | --- | --- | --- |
| S1 | Support agents find a member by mobile phone number or card number. | F | yes | CAN-009 |
| S2 | Member lookup results appear while the member is still on the call. | Q | yes | CAN-010 |
| S3 | Support agents find the purchase behind a missing-points claim by its receipt number. | F | yes | CAN-011 |
| S4 | A points adjustment above 5,000 points needs approval by a second support user. | F | yes | R-062 (existing) |
| S6 | Support agents do not see full NRIC or card numbers of members. | C | yes | CAN-013 |

**Detail worth noting.** Daniel asked for "a big 'fix missing points' button". The agent recorded it as a `solution` (C5) and kept only the need behind it: find the purchase by receipt number (CAN-011). "Instant" (C4) stays vague with an open question: what wait is too long, measured from search to result? Open questions also name owners: Grace Lim (SH-03) for the 5,000 threshold and Farid Osman (SH-04) for the NRIC rule.

Full example: [`skills/elicitation/interview-guide/examples/`](../../skills/elicitation/interview-guide/examples/)

## What comes next

- [`requirement-classifier`](requirement-classifier.md) on the new CAN-IDs, then [`requirement-phrasing`](requirement-phrasing.md).
- [`quality-requirements`](quality-requirements.md) when several summary rows are vague quality statements.
- Feeds back to [`glossary`](glossary.md) with `term` rows (here "goodwill points"), [`source-inventory`](source-inventory.md) to register the interview, [`stakeholder-map`](stakeholder-map.md) for people named in the close, and [`conflict-detector`](conflict-detector.md) when the interviewee contradicts an agreed requirement.

# Guide: `interview-guide`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | user (you start it with `/interview-guide`; Claude Code plugin: `/re-skills:interview-guide`; Codex: `$interview-guide`). Argument hint: `[role or stakeholder, duration, topic] or [notes file]` | P1 | `requirements/elicitation/interview-<role>.md` |

Skill definition: [`skills/elicitation/interview-guide/SKILL.md`](../../skills/elicitation/interview-guide/SKILL.md)

## What it does

It works in two phases. Phase A prepares a time-boxed interview script for one role: at most three goals, a warm-up, an open-to-closed question funnel, quality probes based on the ISO/IEC 25010 characteristics, constraint probes, a confirmation block and a close, under an interview ID `I-nn`. Phase B turns your notes or transcript into a masked capture sheet and a summary in the same file, then hands the file to [`artifact-mining`](artifact-mining.md), which mines the candidates from it and is the only skill that writes `requirements/candidates.csv`.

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
- **Notes stay honest.** The capture sheet holds only what the notes say, with fillers removed and anything unintelligible written `[unclear]` with an open question. A vague "instant" stays vague; no number nobody said is added.
- **Consent decides what is kept.** A transcript is written only when the header says exactly `record agreed`. With `notes only`, `TBD` or no field you get capture rows only, and an open question asks whether a record may be kept.
- **Personal data is masked as it is written.** A person becomes `[name]`, with the role in parentheses when `stakeholders.md` names it; phone, email, card and ID numbers get their mask tokens.
- **A solution idea is kept apart from the need.** It is recorded as `solution` with the need behind it, and `artifact-mining` mines the need, not the button.

## How to use it

1. **Phase A.** Run `/interview-guide customer support lead Daniel Ng, 30 min video call tomorrow, about member lookups and points adjustments`. Missing interviewee, duration, topic or format are asked in one batch. The agent never invents the interviewee's name.
2. The agent reads `stakeholders.md`, `sources.csv`, `context.md`, `glossary.md` and the related requirements and candidates, and allocates the next interview ID.
3. It sets the goals, builds the script with time boxes that add up to the duration, and writes `interview-<role>.md` with `Status=planned`. You edit it.
4. Ask for consent to take notes at the start, then run the interview.
5. **Phase B.** Run `/interview-guide notes for I-03 below` and paste the notes or transcript, or give a notes file.
6. The agent checks `Consent`, writes a `T<n>` transcript only with `record agreed`, fills the capture sheet (`C1`, `C2`, ...) with the `T` rows each rests on, and writes the summary (`S1`, `S2`, ...) with a kind guess and whether the read-back confirmed it. It sets `Status=summarized`, lists open questions with owners and runs [`artifact-mining`](artifact-mining.md) on the file, or tells you to install it. Send the summary to the interviewee for confirmation.

**Non-interactive runs:** phase A fills unknown fields with `TBD` and still produces the full script. Phase B writes the transcript (only with `record agreed`), capture sheet and summary directly, then runs `artifact-mining` when it is installed.

```mermaid
flowchart TD
  A["Role, duration, topic"] --> B["Goals, at most three"]
  B --> C["Funnel: warm-up, open, closed,<br/>quality, constraints, confirm, close"]
  C --> D["interview-role.md, status planned"]
  D --> E["Run the interview"]
  E --> F["Notes or transcript"]
  F --> K["Consent check, transcript<br/>only if record agreed"]
  K --> G["Capture sheet C1, C2, ..."]
  G --> H["Summary S1, S2, ..."]
  H --> I["artifact-mining writes<br/>the candidates"]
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

**Phase B (2026-11-05), part of the summary.** The header says `Consent: notes only`, so the file has capture rows and no transcript.

| Ref | Statement | Kind | From | Confirmed |
| --- | --- | --- | --- | --- |
| S1 | Support agents find a member by mobile phone number or card number. | F | C3 | yes |
| S2 | Member lookup results appear while the member is still on the call. | Q | C4 | yes |
| S3 | Support agents find the purchase behind a missing-points claim by its receipt number. | F | C5 | yes |
| S4 | A points adjustment above 5,000 points needs approval by a second support user. | F | C7 | yes |
| S6 | Support agents do not see full NRIC or card numbers of members. | C | C9 | yes |

S4 restates R-062, so it stays a summary row. `artifact-mining` then mines `interview-support-lead.md` and writes CAN-009 to CAN-013 with locations such as `#C3`; the interview file holds no candidate ID.

**Detail worth noting.** Daniel asked for "a big 'fix missing points' button". The agent recorded it as a `solution` (C5) and kept only the need behind it: find the purchase by receipt number (S3). In C7 the finance controller's name appears as `[name] (finance controller)`. "Instant" (C4) stays vague with an open question: what wait is too long, measured from search to result? Open questions also name owners: Grace Lim (SH-03) for the 5,000 threshold and Farid Osman (SH-04) for the NRIC rule.

Full example: [`skills/elicitation/interview-guide/examples/`](../../skills/elicitation/interview-guide/examples/). The candidates mined from it are in [`artifact-mining`'s `examples/evidence/interview-expected.csv`](../../skills/elicitation/artifact-mining/examples/evidence/interview-expected.csv).

## What comes next

- [`artifact-mining`](artifact-mining.md) on the interview file: it writes the candidates and checks the file for unmasked personal data.
- [`requirement-classifier`](requirement-classifier.md) on the new CAN-IDs, then [`requirement-phrasing`](requirement-phrasing.md).
- [`quality-requirements`](quality-requirements.md) when several summary rows are vague quality statements.
- Feeds back to [`glossary`](glossary.md) with `term` rows (here "goodwill points"), [`source-inventory`](source-inventory.md) to register the interview, [`stakeholder-map`](stakeholder-map.md) for people named in the close, and [`conflict-detector`](conflict-detector.md) when the interviewee contradicts an agreed requirement.

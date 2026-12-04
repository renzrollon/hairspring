# Guide: `elicitation-workshop`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | user (you start it with `/elicitation-workshop`; Claude Code plugin: `/re-skills:elicitation-workshop`; Codex: `$elicitation-workshop`). Argument hint: `[objective, duration, participants, remote or on-site] or [board export]` | P2 | `requirements/elicitation/workshop-<slug>.md`, appended rows in `requirements/candidates.csv` |

Skill definition: [`skills/elicitation/elicitation-workshop/SKILL.md`](../../skills/elicitation/elicitation-workshop/SKILL.md)

## What it does

It works in two phases. Phase A designs the workshop: objective, participants with a role gap check, technique selection (brainstorming, brainstorming paradox, 6-3-5 brainwriting, six thinking hats, morphological matrix, story mapping), a time-boxed agenda, facilitation notes and a parking lot. Phase B captures a board export: every idea lands as a candidate with a Kano tag in `requirements/candidates.csv`.

## When to use it

- Several stakeholders should generate, combine or structure ideas together: "plan a workshop to find delighters", "run a story mapping session", "brainstorm what members want".
- You have a workshop board export, photos or notes to capture.

**Skip it** when you need one stakeholder at a time, or the question is which technical solution to build. That is a design decision.

| Instead, when... | Use |
| --- | --- |
| One stakeholder at a time, or a sensitive topic | [`interview-guide`](interview-guide.md) |
| Many people should confirm or quantify findings | [`questionnaire-builder`](questionnaire-builder.md) |
| You must choose between technical designs | [`conflict-to-decision`](conflict-to-decision.md) or an ADR |
| The items exist and need ranking | [`prioritization`](prioritization.md) |

## Why use it

- **A workshop without an objective is a meeting where the loudest idea wins.** The objective names a work product and a decision owner.
- **The technique fits the goal and the group.** The plan lists at least two options considered, with one line on why each was chosen or not.
- **Missing roles are flagged.** The agent names who the topic needs but is not invited, for example security or finance.
- **Every converge step is planned.** Cluster, dot vote and Kano tagging are in the agenda, so output is ranked and tagged, not a wall of notes.
- **Nothing on the board is lost or invented.** Each idea gets a candidate or a parking-lot entry with an owner. Ideas that contradict a requirement are parked and routed.

## How to use it

1. **Phase A.** Run `/elicitation-workshop` with the objective, duration, participants and format. Missing facts are asked in one batch; participant names are never invented.
2. The agent reads the workspace, writes the objective as one sentence, checks the participants and selects the technique.
3. It builds the agenda (blocks add up to the duration, with a converge step) and facilitation notes, then writes `workshop-<slug>.md` with `Status=planned`. You edit the plan.
4. Run the workshop.
5. **Phase B.** Run `/elicitation-workshop capture the board export below for workshop-<slug>` and paste the export: technique, round, note, cluster, dots, Kano.
6. The agent writes one capture row per idea in the participants' words, merges duplicates, parks off-topic ideas and appends one candidate per kept idea with `Technique=workshop`. It sets `Status=captured` and lists the top-voted ideas and next steps.

**Non-interactive runs:** phase A uses `TBD` for missing frame facts and still produces the full agenda. Phase B captures and lands candidates directly.

```mermaid
flowchart TD
  A["Objective, duration, participants"] --> B["Check roles, pick technique"]
  B --> C["Agenda and facilitation notes"]
  C --> D["workshop-slug.md, status planned"]
  D --> E["Run the workshop"]
  E --> F["Board export"]
  F --> G["Capture rows W1, W2, ..."]
  G --> H["Candidates with Kano tags,<br/>parking lot with owners"]
  H --> I["requirement-classifier,<br/>prioritization"]
```

## Example (loyalty-points sample)

**Input (phase A, 2026-11-05).** "90-minute remote workshop on 2026-11-12 to find delighters for redeeming points in the member app. Mei Tan decides. Invite Priya Raman, Daniel Ng, Arjun Pillai and two app members Priya recruits. I facilitate." The facilitator is Wei Jie Chua (SH-08).

**The plan.** Objective: a list of candidate redemption ideas, tagged by Kano category, for Mei Tan (SH-01) to shortlist. The agent chose the brainstorming paradox as a warm-up and 6-3-5 brainwriting as the main technique (exactly six participants, equal voice). It flagged two missing roles: the security architect or a fraud analyst (sharing and donating points open fraud paths) and the finance controller (paying with points changes liability accounting).

| Start | Min | Block | Technique |
| --- | --- | --- | --- |
| 0:00 | 10 | Opening | Objective, rules, Kano questions |
| 0:10 | 15 | Warm-up | Brainstorming paradox |
| 0:25 | 30 | Ideas | 6-3-5 brainwriting, 6 rounds of 5 min |
| 1:00 | 10 | Cluster | Silent affinity clustering |
| 1:10 | 5 | Vote | Dot voting, 5 dots each |
| 1:15 | 10 | Kano | Two Kano questions per voted idea |
| 1:25 | 5 | Close | Parking lot review |

**Capture (phase B, 2026-11-12), part of the table:**

| # | Idea (participants' words) | Votes | Kano | Candidate |
| --- | --- | --- | --- | --- |
| W2 | make people print the voucher at a kiosk first | 3 | dissatisfier | CAN-016 |
| W5 | pay part of the bill with points right at checkout, no voucher | 5 | delighter | CAN-019 |
| W7 | share points with my family | 6 | delighter | CAN-021 |

Duplicate "family pool" merged into W7; one noise note discarded. In total 10 ideas became CAN-015 to CAN-024.

**Parking lot:**

| # | Item | Why parked | Next step |
| --- | --- | --- | --- |
| P1 | birthday bonus surprise (3 votes) | Earning, out of objective | Keep for an earning session |
| P2 | pay with points for online orders (1 vote) | No online shop inside the system context | `system-context`: boundary question |
| P3 | points never expire!! (3 votes) | Contradicts R-063 (expiry 12 months after posting) | `conflict-detector` |

Next steps include a fraud-path review of CAN-020 and CAN-021 by Lena Koh (SH-05) and a liability review of CAN-019 by Grace Lim (SH-03).

Full example: [`skills/elicitation/elicitation-workshop/examples/`](../../skills/elicitation/elicitation-workshop/examples/)

## What comes next

- [`requirement-classifier`](requirement-classifier.md) on the new CAN-IDs to refine Kano tags and F/Q/C, then [`prioritization`](prioritization.md) for the top ideas and [`requirement-phrasing`](requirement-phrasing.md) for the ones the owner accepts.
- Feeds back to [`conflict-detector`](conflict-detector.md) with parked ideas that contradict requirements, [`glossary`](glossary.md) with new terms, [`system-context`](system-context.md) with ideas that move the system boundary, and [`source-inventory`](source-inventory.md) to register the workshop as a source.

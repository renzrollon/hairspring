# Guide: `observation-protocol`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | user (you start it with `/observation-protocol`) | P2 | `requirements/elicitation/observation-<slug>.md` |

Skill definition: [`skills/elicitation/observation-protocol/SKILL.md`](../../skills/elicitation/observation-protocol/SKILL.md)

## What it does

It plans a field observation or apprenticing session, then writes up what was seen. The plan holds at most three focus questions, the method, site and time window, a consent note, a capture template and a same-day debrief script. The write-up records each episode with its trigger, workaround and frequency, and a synthesis names the need behind each workaround. The file is then handed to [`artifact-mining`](artifact-mining.md), which mines the candidates from it and is the only skill that writes `requirements/candidates.csv`.

## When to use it

- People cannot easily describe their work, and interviews keep missing steps.
- You suspect workarounds: a paper list under the till, a supervisor key used every hour.
- You have field notes and need them written up: "shadow the cashiers at peak", "watch how support handles a dispute", "apprentice with ops for a day".

**Skip it** when the people can tell you what you need and the work has no hidden steps. Never use it to watch people without their knowledge: the skill refuses to plan covert observation or recording of customers.

| Instead, when... | Use |
| --- | --- |
| You can ask stakeholders directly | [`interview-guide`](interview-guide.md) |
| The evidence is in tickets, logs, code or documents | [`artifact-mining`](artifact-mining.md) |
| You need to know how widespread an observed problem is | [`questionnaire-builder`](questionnaire-builder.md), after this skill |

## Why use it

- **It finds what people no longer notice.** Workarounds are evidence of a gap in the system, not of careless staff.
- **Observed and reported frequency stay apart.** "4 in 4 h" is a count. "Every shift" is what people said in the debrief. Both go into the candidate.
- **Consent comes first.** Observation is always announced and agreed by the site manager and each observed person. Notes only by default; no transcript or other record is kept.
- **Personal data is masked as it is written.** Capture, debrief and synthesis rows use mask tokens such as `[member]`, `[phone]` and `[card]`.
- **Nothing is inferred.** The capture table holds what was seen and said. Every need in the synthesis lists its episodes `O<n>`, and `artifact-mining` cites an episode and a quote from it.
- **One session is not the truth.** The write-up states the limits: one site, one time slot.

## How to use it

1. Run `/observation-protocol` with the work, site, time window, roles and observer. Claude Code plugin: `/re-skills:observation-protocol`. Codex: `$observation-protocol`. Argument hint: `[work to observe, site, time window, roles] or [field notes]`.
2. Phase A, plan. The agent reads the workspace (stakeholders, context, glossary, earlier interviews), asks one batch for missing frame facts, and writes the focus questions, method, consent note, capture template and debrief script. Status is `planned`.
3. Get the agreement named in the plan before the session. Run the session. Take written notes only.
4. Phase B, write up. Run `/observation-protocol` again and paste your field notes and debrief notes.
5. The agent fills the capture table (one row per kind of episode, customer data masked) and records the debrief.
6. It fills the synthesis (one row per need, with its `O` episodes, the observed and reported frequency and a Kano tag), lists open questions and sets Status to `written up`. It then runs [`artifact-mining`](artifact-mining.md) on the file, or tells you to install it; the agent writes no candidate ID into the file.

```mermaid
flowchart TD
  A["Work to observe"] --> B["Phase A: focus questions,<br/>method, consent note"]
  B --> C["Capture template and<br/>debrief script"]
  C --> D["Session with consent,<br/>written notes"]
  D --> E["Phase B: capture table<br/>from field notes"]
  E --> F["Same-day debrief notes"]
  F --> G["Synthesis: one row per need"]
  G --> H["artifact-mining writes<br/>the candidates"]
```

## Example (loyalty-points sample)

**Input.** Run 1, 2026-11-12: a half-day shadowing of two cashiers at the Tampines store during the Wednesday 2026-11-18 evening peak. Observer: Wei Jie Chua (SH-08). Process owner: Arjun Pillai (SH-02). Run 2 on 2026-11-18 passes the field notes.

**Part of the capture table:**

| # | Task | Trigger | Workaround | Observed | Reported | Quote |
| --- | --- | --- | --- | --- | --- | --- |
| O1 | Identify the member at the till | QR scan fails on a dim phone screen | Asking the member to change phone settings | 4 in 4 h | "every shift, many times" | "Happens all the time with old phones." |
| O2 | Earn points when the member cannot be identified | Scan fails and the member is in a hurry | Notepad of receipt and phone numbers for support | 4 in 4 h | "every shift" | "Support adds the points later if they call." |
| O3 | Apply a voucher | Till rejects it as "invalid code" while the app shows it active | Manual discount with the supervisor key | 2 in 4 h | "a few times a week" | "invalid code" |

**Rows `artifact-mining` later writes to the candidate register from this file** (the observation file itself holds no candidate ID):

```csv
CAN-025,Cashiers identify a member at the till when the QR code on the member's phone cannot be scanned.,F,observation,observation-tampines-evening-checkout 2026-11-18,...#O1,...,confirm,...,Arjun Pillai (SH-02),dissatisfier,
CAN-026,Points of a purchase whose member was not identified at the till can be added later from the receipt.,F,observation,...,...#O2,...,confirm,...,Mei Tan (SH-01),dissatisfier,
```

Five candidates come out of this session (CAN-025 to CAN-029), each citing its episode as the location (`...#O1`) and a quote from it. **Limits stated in the file:** one store, one Wednesday evening. The cashiers say Friday is worse and that they worked more carefully while watched.

Full example: [`skills/elicitation/observation-protocol/examples/`](../../skills/elicitation/observation-protocol/examples/). The candidates mined from it are in [`artifact-mining`'s `examples/evidence/observation-expected.csv`](../../skills/elicitation/artifact-mining/examples/evidence/observation-expected.csv).

## What comes next

- [`artifact-mining`](artifact-mining.md) on the observation file: it writes the candidates and checks the file for unmasked personal data.
- [`requirement-classifier`](requirement-classifier.md) on the new CAN-IDs, then [`prioritization`](prioritization.md): confirmed dissatisfiers usually rank as must-haves.
- [`process-flow`](process-flow.md) to draw the observed as-is flow from the steps column.
- Feeds back to [`glossary`](glossary.md) with terms heard on site, [`source-inventory`](source-inventory.md) to register the session, and [`questionnaire-builder`](questionnaire-builder.md) to check how widespread a workaround is.

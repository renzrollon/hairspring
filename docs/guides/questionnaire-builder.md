# Guide: `questionnaire-builder`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | user (you start it with `/questionnaire-builder`) | P2 | `requirements/elicitation/questionnaire-<slug>/` with `questionnaire.md`, `form-import.csv`, `analysis.csv` |

Skill definition: [`skills/elicitation/questionnaire-builder/SKILL.md`](../../skills/elicitation/questionnaire-builder/SKILL.md)

## What it does

It turns findings from interviews or observation into hypotheses, writes one neutral question per hypothesis, and fixes the analysis before anyone answers: metric, threshold and minimum number of answers. It produces a form definition and an analysis sheet. After the survey closes, a bundled script fills the analysis sheet from the response export, and the agent reports which hypotheses hold.

## When to use it

- Interview or observation findings must be checked with a larger group: "survey the cashiers", "validate these findings with 100 agents".
- You want a form for Google Forms or Microsoft Forms: "make a Google Form for this".
- A survey export is ready and must be analyzed.

**Skip it** when nobody has voiced the needs yet. A questionnaire confirms findings. It rarely discovers them.

| Instead, when... | Use |
| --- | --- |
| Needs are not yet voiced | [`interview-guide`](interview-guide.md) or [`observation-protocol`](observation-protocol.md) |
| One task needs a few answers before coding | [`clarifying-questions`](clarifying-questions.md) |
| The input is free-text feedback (tickets, reviews) | [`artifact-mining`](artifact-mining.md) |
| The items exist and need a ranking | [`prioritization`](prioritization.md) |

## Why use it

- **Cut-offs are agreed before fielding.** A named owner agrees the threshold and MinN first. Nobody moves them after the data comes in.
- **One hypothesis per question.** No double-barrelled, leading or loaded wording. Scales are labeled.
- **No invented numbers.** An unagreed threshold stays `TBD`, and the result is `inconclusive`. A value below the threshold is `not supported`, even if it is a majority.
- **Privacy by default.** No personal data unless a hypothesis needs it and a named person approves.
- **The analysis is reproducible.** The same script and the same rules give the same numbers.

## How to use it

1. Run `/questionnaire-builder` with the findings, the population and the form tool. Claude Code plugin: `/re-skills:questionnaire-builder`. Codex: `$questionnaire-builder`. Argument hint: `[findings or hypotheses, population, form tool] or [response export]`.
2. Phase A, build. The agent asks one batch for what is missing: purpose, population, owner, form tool. Unknown population size stays `TBD`.
3. It writes one hypothesis per finding, each with its source. You and the owner agree the metric, threshold and MinN. The agent records who agreed and when.
4. It writes `questionnaire.md`, `form-import.csv` and `analysis.csv`, and tells you how to build the form in your tool. Neither tool imports the CSV natively.
5. Run the pilot, fix the wording in both files, then field the survey.
6. Phase B, analyze. Run `/questionnaire-builder` with the response export. The agent runs `scripts/analyze_responses.py`, fills `analysis.csv` and the *Results* section, and sets Status to `analyzed`.

```mermaid
flowchart TD
  A["Findings from interviews<br/>or observation"] --> B["Hypotheses H1..Hn<br/>with sources"]
  B --> C["Owner agrees metric,<br/>threshold, MinN"]
  C --> D["Questions, form-import.csv,<br/>analysis.csv"]
  D --> E["Pilot, then field"]
  E --> F["Response export"]
  F --> G["analyze_responses.py<br/>fills analysis.csv"]
  G --> H["Results: supported,<br/>not supported, inconclusive"]
```

## Example (loyalty-points sample)

**Input.** 2026-11-10: validate four findings from interviews I-02 and I-03 with cashiers in all 140 stores, plus one open question. Owner: Arjun Pillai (SH-02), Google Forms. Mei Tan (SH-01) and Arjun agreed the cut-offs on 2026-11-10. Farid Osman (SH-04) approved on 2026-11-11 that the form collects no names, emails or staff numbers.

**Hypotheses and results after 48 responses (2026-11-20):**

| H | Hypothesis | Supported if | Value | Result |
| --- | --- | --- | --- | --- |
| H1 | Scanning a member's QR code fails at the first try often enough to matter | At least 30% answer 4 or 5 on Q01 | 33.3% (N 48) | supported |
| H2 | Cashiers would use manual entry of the member number | At least 60% answer 4 or 5 on Q02 | 70.2% (N 47) | supported |
| H3 | Cashiers cannot tell members when points will appear | At least 60% answer 1 or 2 on Q03 | 54.2% (N 48) | not supported |
| H4 | Vouchers are rejected at the till often enough to matter | At least 30% answer 4 or 5 on Q04 | 20.8% (N 48) | not supported |

**Rows of `analysis.csv` after the script ran:**

```csv
Item,Hypothesis,Metric,Threshold,MinN,N,Missing,Distribution,Value,Result,Notes
Q01,H1,top2,>=30%,40,48,0,1=6; 2=12; 3=14; 4=11; 5=5,33.3%,supported,
Q03,H3,bottom2,>=60%,40,48,0,1=9; 2=17; 3=10; 4=8; 5=4,54.2%,not supported,
```

H3 is reported to Mei Tan (SH-01). The cut-off is not reinterpreted. Q05 (what cashiers do when a scan fails) has no agreed threshold and is reported as a distribution only. The open question Q06 is coded by hand into themes.

Full example: [`skills/elicitation/questionnaire-builder/examples/`](../../skills/elicitation/questionnaire-builder/examples/)

## What comes next

- [`requirement-phrasing`](requirement-phrasing.md) for supported hypotheses, citing the result in the rationale. Use [`prioritization`](prioritization.md) when results rank needs.
- Feeds back to [`artifact-mining`](artifact-mining.md) with the open-answer column, [`requirement-classifier`](requirement-classifier.md) when results change a Kano or F/Q/C guess, and the owner of each `not supported` hypothesis.

# Guide: `artifact-mining`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Elicitation | model (the agent starts it when the task matches) | P0 | `requirements/candidates.csv` (appended rows; this skill is its only writer) |

Skill definition: [`skills/elicitation/artifact-mining/SKILL.md`](../../skills/elicitation/artifact-mining/SKILL.md)

## What it does

It reads existing artifacts (specs, terms, regulations, legacy code, stored procedures, config, API contracts, tickets, runbooks, support logs) and the evidence files under `requirements/elicitation/` that the interview, workshop and observation skills write, and extracts candidate requirements into `requirements/candidates.csv`. It is the only skill that writes that file. Each candidate gets a `CAN-nnn` ID, a verbatim quote with its `file:line` location, a first guess at F, Q or C, and a disposition: `keep`, `drop` or `confirm`. A person confirms old behavior before it survives.

## When to use it

- You migrate or replace a legacy system and ask "what does the old module actually do?".
- You want to extract requirements from a spec, a repo or an API contract, or mine support tickets.
- `sources.csv` plans `document-analysis`, `system-archaeology` or `feedback-analysis` for a source.
- An interview, workshop or observation file under `requirements/elicitation/` is ready for mining: [`interview-guide`](interview-guide.md), [`elicitation-workshop`](elicitation-workshop.md) and [`observation-protocol`](observation-protocol.md) hand it over.

**Skip it** when the information is in people's heads, or the candidates are already confirmed.

| Instead, when... | Use |
| --- | --- |
| You need answers from a person for a task | [`clarifying-questions`](clarifying-questions.md) |
| You plan a conversation with a stakeholder (it writes the evidence file this skill then mines) | [`interview-guide`](interview-guide.md) |
| You need the list of sources and a technique per source first | [`source-inventory`](source-inventory.md) |
| Candidates are confirmed and need EARS wording | [`requirement-phrasing`](requirement-phrasing.md) |

## Why use it

- **Code shows behavior, not intent.** A rule backed only by legacy code, config or a runbook is never `keep`. It becomes `confirm` with a named owner.
- **Obsolete rules do not get rebuilt by default.** Hard-coded past campaigns and "temporary" hacks are dropped or confirmed instead of copied.
- **Every candidate is checkable.** The quote and location are verified by `scripts/check_candidates.py`, so nothing is paraphrased from memory.
- **Implementation detail is filtered out.** Table, queue and class names are dropped; a quality need behind them becomes a separate `Q` candidate.
- **Evidence files are mined, not copied.** An interview, workshop or observation file becomes candidates with `Technique` `interview`, `workshop` or `observation` and a location such as `requirements/elicitation/interview-support-lead.md#C3`. The quote must appear in the cited row, and the same check finds unmasked personal data in the file.
- **"We need parity" is not evidence.** The agent keeps those rows `confirm` and offers one confirmation batch to the person who wants parity.

## How to use it

1. Point the agent at the artifacts: "Mine the legacy points-posting procedure for candidate requirements. Check it against the programme terms." The skill starts when the conversation matches. You can also ask for it by name: "use the artifact-mining skill" (Claude Code plugin: `/re-skills:artifact-mining`).
2. The agent lists each artifact with its source ID from `sources.csv` and its technique. Files outside the repo must be placed in it first. An evidence file under `requirements/elicitation/` has technique `interview`, `workshop` or `observation`, and its candidates cite the capture row (`#C3`, `#W5`, `#O1`).
3. It reads each artifact in full for signals such as business constants, conditions, limits, schedules, external calls, permissions, retention and comments like "must", "legal" or "temporary". It writes one candidate per behavior in domain words.
4. It sets a disposition and a one-sentence reason per row, and an owner for every `confirm`. A behavior found in several places is one row.
5. It runs `python3 <skill-dir>/scripts/check_candidates.py` to check columns, IDs and that every quote sits at its location. With `--evidence requirements/elicitation/` it also lists evidence files nobody has mined, capture rows no candidate cites, and personal data that is not masked.
6. It shows counts per disposition and the `confirm` list grouped by owner, then appends the rows to `requirements/candidates.csv`.

**Non-interactive runs:** the agent appends rows directly, never sets `keep` beyond the evidence rule, and ends with counts, the `confirm` rows by owner and any artifact it could not read.

```mermaid
flowchart TD
  A["Artifacts, evidence files<br/>and sources.csv"] --> B["Read in full, find signals"]
  B --> C["One candidate per behavior<br/>with quote and location"]
  C --> D{"Evidence"}
  D -- "current authoritative source" --> E["keep"]
  D -- "legacy-only, conflict, defect" --> F["confirm with owner"]
  D -- "obsolete or implementation detail" --> G["drop"]
  E --> H["check_candidates.py, append rows"]
  F --> H
  G --> H
  H --> I["requirement-classifier,<br/>requirement-phrasing"]
```

## Example (loyalty-points sample)

**Input.** "Mine the legacy points-posting procedure for candidate requirements. Check it against the programme terms." The artifacts are `legacy/loyalty/sp_post_points.sql` (S-04, system-archaeology) and the programme terms draft v3 (S-01, document-analysis).

**Result:** 8 candidates, CAN-001 to CAN-008, with 0 checker errors. Two are `keep`, two `drop`, four `confirm`.

| ID | Statement | Disposition | Reason | Owner |
| --- | --- | --- | --- | --- |
| CAN-001 | Pending points are posted once the purchase is more than 24 hours old. | keep | Backed by S-01 4.3 | |
| CAN-003 | Members earn 1 point per SGD 1 spent, rounded down per transaction. | keep | Backed by S-01 4.1 | |
| CAN-004 | Purchases at stores 17 and 23 made before 2019-12-31 earn triple points. | drop | Probable obsolete rule: a hard-coded 2019 campaign marked temporary | |
| CAN-005 | The points earned on one transaction are capped at 5000. | confirm | Legacy-only rule of uncertain origin; not in S-01 | Mei Tan (SH-01) |

CAN-002, CAN-006 and CAN-008 are also `confirm` (owners Mei Tan, Grace Lim and Wei Jie Chua), and CAN-007 is dropped as implementation detail (CRM staging table).

**Candidate row as written (CAN-005):**

```csv
CAN-005,The points earned on one transaction are capped at 5000.,F,system-archaeology,S-04,legacy/loyalty/sp_post_points.sql:16-17,IF v_points > 5000 THEN ... v_points := 5000; -- cap per transaction (ops request 2016?),confirm,Legacy-only rule of uncertain origin; not in S-01.,Mei Tan (SH-01),,
```

**Not candidates:** the cursor loop and the status codes `P` and `X` are implementation. The codes go to `glossary` (`P` = pending, `X` = posted).

**Evidence files.** Run on the interview file `requirements/elicitation/interview-support-lead.md`, the skill writes rows such as CAN-009 with `Technique=interview`, `Source=I-03` and location `...#C3`, and the same for the workshop and observation examples. They are in [`examples/evidence/`](../../skills/elicitation/artifact-mining/examples/evidence/).

Full example: [`skills/elicitation/artifact-mining/examples/`](../../skills/elicitation/artifact-mining/examples/)

## What comes next

- [`requirement-classifier`](requirement-classifier.md) on the `keep` rows when F/Q/C is unclear, then [`requirement-phrasing`](requirement-phrasing.md) to write them as requirements.
- [`clarifying-questions`](clarifying-questions.md) with the `confirm` rows, one batch per owner, or [`interview-guide`](interview-guide.md) for an owner with many. Its interview, [`elicitation-workshop`](elicitation-workshop.md) and [`observation-protocol`](observation-protocol.md) files come back here to be mined.
- Feeds back to [`glossary`](glossary.md) with legacy terms, [`system-context`](system-context.md) with interfaces found in code, [`constraints-register`](constraints-register.md) with `C` candidates, and [`source-inventory`](source-inventory.md) with artifacts that had no source ID.

# Guide: `conflict-detector`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Negotiation | model (the agent starts it when the task matches) | P1 | `requirements/conflicts.md` (CF-nn entries) |

Skill definition: [`skills/negotiation/conflict-detector/SKILL.md`](../../skills/negotiation/conflict-detector/SKILL.md)

## What it does

It compares requirements, constraints and stakeholder positions and registers each real conflict in `requirements/conflicts.md` with an ID (CF-nn), the evidence, a kind (contradiction, overlap, inconsistent conditions, differing level of detail, priority disagreement) and a root-cause type (subject matter, data, interest, value, relationship, structural). It recommends a resolution technique and a route. It decides nothing and edits no requirement.

## When to use it

- Rows from several stakeholders or sources meet, for example before a refinement, a baseline or a design review.
- Two rows set different values for the same thing ("12 vs 18 months"), or a regulation or policy seems to clash with a requirement.
- Stakeholders rank the same item differently.
- You ask "do these contradict?", "any conflicts?" or "who disagrees?".

**Skip it** when the conflict is known and the people are ready to decide, or when you want every quality criterion checked.

| Instead, when... | Use |
| --- | --- |
| The conflict is known and you want to run the resolution session | [`conflict-to-decision`](conflict-to-decision.md) |
| You want a full quality review of the set | [`requirements-review`](requirements-review.md) |
| The defects are wording only (weak words, passive voice, no `shall`) | [`requirement-linter`](requirement-linter.md) |
| One term is used in two senses and nobody disagrees about the requirement | [`glossary`](glossary.md) |

## Why use it

- **No conflicts usually means nobody compared the rows.** A conflict found now costs a conversation. Found in testing, it costs a release.
- **Every entry carries evidence.** At least two requirement IDs, or one requirement and two stakeholder positions, each with a source.
- **The right route.** Relationship and structural conflicts go to escalation. The requirements engineer does not resolve them.
- **No hidden decisions.** The skill never proposes the winning option or a compromise value, and it never changes `requirements.csv`.
- **False alarms are recorded.** Candidates that fail the test go to "Checked, not a conflict" with the reason.

## How to use it

1. Ask for a scan: "Check the redemption, expiry and retention requirements for conflicts." The skill starts on its own when the conversation matches. You can also ask for it by name: "use the conflict-detector skill" (Claude Code plugin: `/re-skills:conflict-detector`).
2. The agent reads the register, glossary, stakeholders, sources, constraints and any existing `conflicts.md`. It skips `withdrawn` and `rejected` rows.
3. It groups rows by subject, scans for the five kinds and confirms each candidate. It asks one question with a recommended answer when the call depends on a missing fact.
4. For each conflict it names the stakeholders and their positions, classifies the root cause and recommends a technique.
5. It routes the entry: `/conflict-to-decision CF-nn` for most types, escalation for relationship and structural conflicts.
6. It shows the register table, and after you confirm writes `requirements/conflicts.md`. Existing entries keep their IDs.

**Non-interactive runs:** every candidate that passes the test is registered on the evidence at hand, with an open question in each uncertain entry.

```mermaid
flowchart TD
  A["requirements.csv and stakeholder positions"] --> B["Group rows by subject"]
  B --> C["Scan for five kinds of conflict"]
  C --> D{"Cannot all be satisfied,<br/>or stakeholders disagree?"}
  D -- "no" --> E["Log under Checked, not a conflict"]
  D -- "yes" --> F["Name positions, classify root cause"]
  F --> G{"Relationship or<br/>structural?"}
  G -- "yes" --> H["Route: escalate to a role"]
  G -- "no" --> I["Route: conflict-to-decision CF-nn"]
  H --> J["Write conflicts.md"]
  I --> J
```

## Example (loyalty-points sample)

**Input.** Wei Jie Chua (SH-08), 2026-11-03: "Before Thursday's refinement, check the redemption, expiry, adjustment and retention requirements for conflicts." The scan covered 10 requirements, the refinement notes of 2026-10-30 and the stakeholder list.

**Register (trimmed):**

| ID | Subject | Kind | Requirements | Type | Recommended technique | Route |
| --- | --- | --- | --- | --- | --- | --- |
| CF-01 | Points expiry period | contradiction | R-060, R-061 | interest | compromise or variants | /conflict-to-decision CF-01 |
| CF-02 | Retention of transaction records vs deletion of personal data | contradiction | R-100, R-101 | subject matter | variants or agreement | /conflict-to-decision CF-02 |
| CF-03 | Redemption minimum boundary | inconsistent conditions | R-041, R-045 | data | agreement | /conflict-to-decision CF-03 |
| CF-05 | Manual member-number entry at the POS | priority disagreement | R-008 | interest | compromise or variants | /conflict-to-decision CF-05 |

**Detail of CF-01:** R-060 (S-01) expires posted points after 12 months; R-061 (SH-07 Priya Raman, 2026-10-29) says 18 months. Grace Lim (SH-03) wants 12 months to limit the points liability. Priya Raman (SH-07) wants 18 months so occasional shoppers reach the redemption minimum. It is type *interest*: each side protects its own target and the facts are not in dispute. Decision-maker: Mei Tan (SH-01), the change authority.

**Checked, not a conflict:** R-060 (12 months) and R-100 (7 years) look like two retention periods, but they cover different subjects: validity of points and retention of transaction records.

**Result:** 5 conflicts (CF-01 to CF-05), none escalated, no requirement changed, 4 open questions.

Full example: [`skills/negotiation/conflict-detector/examples/`](../../skills/negotiation/conflict-detector/examples/)

## What comes next

- [`conflict-to-decision`](conflict-to-decision.md) for each `open` conflict, starting with the one on the highest-priority requirement (here CF-01 and CF-02).
- Feeds back to [`glossary`](glossary.md) when the root cause is one term in two senses, [`stakeholder-map`](stakeholder-map.md) when a position has no owner, and [`requirement-phrasing`](requirement-phrasing.md) when a data conflict is settled by correcting a row. [`requirements-review`](requirements-review.md) reads the register.

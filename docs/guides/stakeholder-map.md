# Guide: `stakeholder-map`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Scope | user (you start it with `/stakeholder-map`; Claude Code plugin: `/re-skills:stakeholder-map`; Codex: `$stakeholder-map`) | P1 | `requirements/stakeholders.md` |

Skill definition: [`skills/scope/stakeholder-map/SKILL.md`](../../skills/scope/stakeholder-map/SKILL.md)

## What it does

It turns a roster, invite list, org chart, RACI or `CODEOWNERS` file into a stakeholder inventory: one row per stakeholder (`SH-nn`) with role, named representative, goals, influence, interest, engagement and availability. It plots a power/interest quadrant and runs a gap check against a role checklist, so missing roles (fraud, legal, data protection, owners of neighboring systems) show up before elicitation starts.

## When to use it

- A project kicks off, or before interviews and workshops are planned.
- You ask "who do we need to talk to?", "who are the stakeholders?" or "who signs this off?".
- You have a roster or org chart and want it rated and checked for gaps.

**Skip it** when the stakeholders are already mapped and nothing changed. To add one person, update the existing `stakeholders.md`: the skill keeps every SH-ID.

| Instead, when... | Use |
| --- | --- |
| You need the external actors, systems and data flows of the system | [`system-context`](system-context.md) |
| You need each stakeholder registered as a source with a planned technique | [`source-inventory`](source-inventory.md) |
| You are preparing a conversation with one stakeholder | [`interview-guide`](interview-guide.md) |
| Two stakeholders disagree on a requirement or priority | [`conflict-detector`](conflict-detector.md) |

## Why use it

- **A requirement nobody asked for is usually a stakeholder nobody asked.** The gap check looks for the roles that are rarely invited.
- **Ratings follow rules, not hunches.** Influence and interest are `high`, `low` or `TBD`; engagement (manage closely, keep satisfied, keep informed) is derived from the two. Rating everyone high is the pitfall the rules prevent.
- **No invented people.** A representative is a named person from your inputs, a `proxy:` entry or `TBD`. Gap roles get `TBD` and an open question.
- **The stakeholder is the role.** The representative can change without renumbering the row.
- **One batch of at most 7 questions** covers missing names, unsettled ratings and availability, highest influence first, each with a recommended answer.

## How to use it

1. Run `/stakeholder-map` and give it a roster, invite list, org chart, RACI or notes. If `requirements/context.md` exists, it adds the persons and system owners from there.
2. The agent lists every role, person and organization with `file:line` evidence and merges duplicates.
3. It fills Role, Representative, Goals, Influence, Interest, Engagement, Availability and Source, using the mapping rules.
4. It asks one batch of questions for what the evidence cannot settle, then checks every applicable role in the role checklist: covered, gap or unclear.
5. It allocates SH-IDs, plots the quadrant (only rows with both ratings known) and shows the table, chart and gap check.
6. After you confirm, it writes `requirements/stakeholders.md` and reports counts per engagement, the gaps and the open questions with owners.

**Non-interactive runs:** the agent rates only where the evidence settles the rule, never invents names, plots only fully rated rows and ends with open questions, each with an owner role.

```mermaid
flowchart TD
  A["Roster, org chart, context.md"] --> B["List roles and people with evidence"]
  B --> C["Rate influence and interest by the rules"]
  C --> D["Ask one batch for missing facts"]
  D --> E["Gap check against the role checklist"]
  E --> F["Allocate SH-IDs, plot quadrant"]
  F --> G["Write stakeholders.md"]
  G --> H["source-inventory, interview-guide"]
```

## Example (loyalty-points sample)

**Input.** Run on 2026-11-04 by Wei Jie Chua (SH-08) from the kick-off roster `notes/stakeholder-roster.md` (Mei Tan, 2026-11-03) and the existing `context.md`.

**Part of the stakeholder table:**

| ID | Role | Representative | Influence | Interest | Engagement |
| --- | --- | --- | --- | --- | --- |
| SH-01 | Head of Loyalty (product owner) | Mei Tan | high | high | manage closely |
| SH-04 | Data protection officer | Farid Osman | high | low | keep satisfied |
| SH-06 | Customer support lead | Daniel Ng | low | high | keep informed |
| SH-09 | TillPoint POS integration manager | TBD | high | low | keep satisfied |
| SH-10 | Member (user group) | TBD | low | high | keep informed |
| SH-11 | Legal counsel for the programme terms | TBD | TBD | TBD | TBD |
| SH-12 | Fraud analyst | TBD | TBD | TBD | TBD |

**Quadrant (trimmed):**

```mermaid
quadrantChart
  title Stakeholders by influence and interest
  x-axis Low interest --> High interest
  y-axis Low influence --> High influence
  quadrant-1 Manage closely
  quadrant-2 Keep satisfied
  quadrant-3 Monitor
  quadrant-4 Keep informed
  SH-01 Head of Loyalty: [0.75, 0.75]
  SH-04 Data protection: [0.25, 0.75]
  SH-09 POS integration: [0.25, 0.67]
  SH-06 Customer support: [0.75, 0.25]
  SH-10 Members: [0.75, 0.17]
```

Not plotted because a rating is `TBD`: SH-03, SH-11 and SH-12.

**Gaps found.** SH-10 (members have no representative), SH-11 (legal counsel for the programme terms) and SH-12 (fraud analyst, because points and vouchers convert to money) were added as rows with representative `TBD`. Open questions also cover the TillPoint contact, QA, owners of the other external systems and audit.

Full example: [`skills/scope/stakeholder-map/examples/`](../../skills/scope/stakeholder-map/examples/)

## What comes next

- [`source-inventory`](source-inventory.md) registers each stakeholder with a representative as a source with a planned technique.
- [`interview-guide`](interview-guide.md) for each `manage closely` stakeholder, and [`elicitation-workshop`](elicitation-workshop.md) when several should work together.
- Feeds back to [`conflict-detector`](conflict-detector.md) when goals contradict, [`system-context`](system-context.md) when a stakeholder names a system missing from `context.md`, and [`glossary`](glossary.md) for role names.

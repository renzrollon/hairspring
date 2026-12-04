# Guide: `system-context`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Scope | user (you start it with `/system-context`; Claude Code plugin: `/re-skills:system-context`; Codex: `$system-context`) | P0 | `requirements/context.md` |

Skill definition: [`skills/scope/system-context/SKILL.md`](../../skills/scope/system-context/SKILL.md)

## What it does

It makes two boundaries explicit before elicitation starts: the system boundary (what the system does itself) and the context boundary (what around it shapes its requirements). It drafts both from the repo, confirms them in a short interview, draws a Mermaid context diagram and writes a context table of external actors, systems, interfaces and data flows. Every unresolved boundary question becomes an open decision `D-nn` with options, a recommendation and an owner.

## When to use it

- A project kicks off, or before elicitation or design starts.
- You ask "what is in scope?", "what does this system talk to?" or "draw the context diagram".
- A migration, integration or new service needs its boundary agreed.

**Skip it** when you need the internal structure (services, queues, databases). That is a C4 container or component view, not a context diagram.

| Instead, when... | Use |
| --- | --- |
| You need the people behind each actor, their influence and availability | [`stakeholder-map`](stakeholder-map.md) |
| You need a register of documents and systems to elicit from | [`source-inventory`](source-inventory.md) |
| A grey zone is ready for a structured decision with options and criteria | [`conflict-to-decision`](conflict-to-decision.md) |

## Why use it

- **Most late requirements are boundary mistakes**: a batch job everyone assumed someone else owned, an interface nobody listed, a regulation that surfaces in acceptance testing.
- **The repo is mined before you are asked.** The agent reads docs, API specs, configuration and scheduled jobs, then asks at most 8 questions, one at a time, each with a recommended answer and its evidence.
- **The agent decides no scope.** An answer like "not decided" or "probably" becomes a `D-nn` with options (one of them "outside"), a recommendation, an owner and status `open`.
- **Every flow is traceable.** Each table row has a source and a status: `confirmed`, `assumed` (from code or docs only) or `grey zone: D-nn`.
- **Diagram and table cannot drift.** The system is one node, one edge per table row, and the agent cross-checks both.

## How to use it

1. Run `/system-context` with kick-off notes, a brief or whatever you have. The skill also reads `README*`, `docs/`, API specs, `docker-compose*` and job definitions.
2. The agent sorts what it found into inside, outside, context and irrelevant. Anything unsure is a grey zone candidate.
3. It interviews you: system name and purpose, grey zones on the system boundary, gaps on the context boundary, then data flow, interface and owner per element. It records who answered and when.
4. It turns unresolved answers into open decisions and writes the context table, one row per data flow, naming people by role.
5. It draws the diagram from the table: a context-boundary subgraph around a system-boundary subgraph that holds exactly one node.
6. After you confirm, it writes `requirements/context.md` and reports the number of elements and flows, the open decisions with owners and the next steps.

**Non-interactive runs:** every element is `assumed` unless a specification or your notes confirm it, every grey zone becomes a `D-nn` with the most likely owner role or `TBD`, and the agent never decides scope.

```mermaid
flowchart TD
  A["Kick-off notes, repo evidence"] --> B["Draft inside, outside,<br/>context, irrelevant"]
  B --> C["Interview: one question at a time"]
  C --> D{"Answer clear?"}
  D -- "no" --> E["Open decision D-nn<br/>with options and owner"]
  D -- "yes" --> F["Context table row"]
  E --> F
  F --> G["Draw diagram from table"]
  G --> H["Cross-check, write context.md"]
  H --> I["stakeholder-map, source-inventory"]
```

## Example (loyalty-points sample)

**Input.** Kick-off on 2026-11-03 with Mei Tan (SH-01) and Wei Jie Chua (SH-08), from `notes/kickoff-2026-11-03.md`. Some answers were open: "Points-expiry batch job: ours after go-live? Mei: not decided."

**Context diagram (trimmed to six of the 16 flows):**

```mermaid
flowchart LR
  subgraph ctx["Context boundary"]
    direction LR
    subgraph sys["System boundary"]
      lps["loyalty-points service<br/>REST API, event consumer, admin console"]
    end
    pos["TillPoint POS"]
    crm["Relay CRM"]
    fraud["Fraud engine"]
    expiry["Points-expiry batch job<br/>grey zone D-01"]
    orders["E-commerce order system<br/>grey zone D-03"]
  end
  pos -->|"1 purchase events"| lps
  lps -->|"6 tier and points summary, nightly"| crm
  lps -->|"7 earn and redeem events"| fraud
  fraud -->|"8 hold and release"| lps
  expiry -.->|"13 expiry runs, D-01"| lps
  orders -.->|"14 in-app purchase events, D-03"| lps
  classDef grey stroke-dasharray: 5 5
  class expiry,orders grey
```

**Open decisions written:**

| ID | Question | Recommended | Owner | Status |
| --- | --- | --- | --- | --- |
| D-01 | Does the service run the points-expiry batch job after go-live, or does the data platform team keep it? | (a) inside: expiry follows the programme terms (S-01) the service implements | SH-01, with the data platform lead | open |
| D-02 | Who produces the printed voucher on the POS receipt? | (a) outside: the POS prints from the validation result (S-02) | SH-01, with SH-09 | open |
| D-03 | Which system sends earn events for purchases made in the app? | (b) the e-commerce order system, which then joins the context | SH-01 | open |

Payments and card terminals are recorded as `irrelevant`: the POS sends the purchase total.

Full example: [`skills/scope/system-context/examples/`](../../skills/scope/system-context/examples/)

## What comes next

- [`stakeholder-map`](stakeholder-map.md) for the people behind each actor and system owner, then [`source-inventory`](source-inventory.md) to register the systems and documents found here.
- [`glossary`](glossary.md) for new terms.
- Feeds back to [`conflict-to-decision`](conflict-to-decision.md) for each `D-nn` that needs a structured decision, and to [`quality-requirements`](quality-requirements.md) and [`constraints-register`](constraints-register.md) for interface qualities and the regulations in the context boundary.

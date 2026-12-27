# ADR 0007: The Interlock brief is a target of `to-openspec`

- Status: accepted
- Date: 2026-12-27

## Context

Interlock takes a change from a rough intent to reviewed OpenSpec artifacts and accepts an explore brief (`/interlock:spec --brief <path>`). Without one, it explores and drafts the requirements itself, which loses the sources, decisions and R-IDs of an agreed set. `SCOPE.md` lists the bridges the project ships, and Interlock was not among them. Interlock composes stock OpenSpec, and `to-openspec` already holds the OpenSpec bridge and its hand-off gate.

## Decision

- The brief is a third target, `interlock-brief`, of `re-lint openspec` and of the `to-openspec` skill, not a new skill or command. It shares the selection, the gate and the requirement blocks of the `openspec` target.
- The brief is written to `<root>/.claude/handoff/`, where Interlock finds it without a flag.
- That path and the `/interlock:spec` command are named in one skill and its references only. No per-agent fork of skill text is made (ADR 0005).
- The owner confirmed the scope and this record on 2026-12-27.

## Consequences

- Interlock is a named bridge in `SCOPE.md`.
- `.claude/` is ignored by git in many repositories, so the hand-off leaves no versioned record until the change folder exists. `--out` changes the root.
- Nothing validates a brief on the Interlock side, so the skill's format reference pins Interlock 1.27.0 and a check date, and is re-checked when Interlock changes.

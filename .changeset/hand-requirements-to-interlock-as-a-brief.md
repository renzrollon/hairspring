---
bump: minor
scope: skills/to-openspec, re-lint
---

`re-lint openspec` (`to_openspec.py`) accepts `--target interlock-brief`: it writes one explore brief, `.claude/handoff/explore-<change>-<stamp>.md`, to pass to `/interlock:spec --brief <path> <change>`, and writes nothing under `openspec/` or `specs/`.

The output of the `openspec` and `spec-kit` targets is unchanged.

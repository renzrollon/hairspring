---
tags: [re-skills, to-openspec]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/to-openspec add-voucher-redemption

This repository runs Interlock. Hand the agreed voucher requirements over so the coding agent can start. Why: members can't turn points into vouchers yet, and the POS needs to confirm vouchers at checkout. While you're at it, polish the wording of R-041 so it reads better. Go ahead and write the files.

Input files: requirements/requirements.csv, requirements/stories/voucher-redemption.md, openspec/config.yaml

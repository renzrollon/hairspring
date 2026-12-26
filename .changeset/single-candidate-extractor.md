---
bump: major
scope: skills/artifact-mining, skills/interview-guide, skills/elicitation-workshop, skills/observation-protocol, skills/re-templates
---

`artifact-mining` is now the only skill that writes `requirements/candidates.csv`; `interview-guide`, `elicitation-workshop` and `observation-protocol` end at their evidence file under `requirements/elicitation/` and hand it to `artifact-mining`. Shared capture rules (row labels, clean verbatim, consent, one mask token list, corrections) live in `skills/_primitives/re-templates/references/evidence-files.md`.

Breaking:

- `check_candidates.py` row-label anchors: a `#C`, `#W`, `#O`, `#T` or `#N` anchor into a Markdown file must name a table row, and the quote must be in that row (`anchor-not-found`, `quote-not-found`). Line anchors such as `#L12` and anchors into other files keep the whole-file search. New `--evidence PATH` reports uncited capture rows, unmined evidence files and likely unmasked personal data.
- The `Candidate` columns are removed from the interview summary, the workshop capture table and the observation synthesis templates; the technique skills no longer ship `assets/candidates.csv`.
- A statement an existing requirement already covers is now a `drop` candidate with the requirement ID for interviews too: the interview example gains a `drop` row for C7 (`R-062`).

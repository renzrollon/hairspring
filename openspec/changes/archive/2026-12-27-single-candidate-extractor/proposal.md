# Proposal

## Why

Four elicitation skills each restate how to write a `requirements/candidates.csv` row and pick a disposition, and the four versions have drifted: different disposition rules, different personal-data mask lists, and two skills with no masking rule for files that get committed. The same skills accept raw transcripts and whiteboard photos with no rule for turning them into evidence. The IREB AI4RE templates separate Transcribe from Extract; the catalogue does both inside every technique skill.

## What Changes

- `interview-guide`, `elicitation-workshop` and `observation-protocol` end at their evidence file under `requirements/elicitation/`. They no longer append to `requirements/candidates.csv`, no longer ship a copy of its header, and hand the evidence file to `artifact-mining` when an `artifact-mining` that reads evidence files is installed. Otherwise they name it as the next step and say the file has not been checked for personal data.
- `artifact-mining` becomes the only skill that writes `requirements/candidates.csv`. It gains evidence files as an input, with the techniques `interview`, `workshop` and `observation`, and one disposition table that holds the three technique rules.
- A statement that an existing requirement already covers is recorded as a `drop` candidate with the requirement ID for every technique. **BREAKING** for `interview-guide`, which wrote no row for it.
- Phase B of the technique skills gains a capture step: a clean record of the raw material (transcript turns, board notes), kept only when the evidence file records `record agreed`, and drawn diagrams as Mermaid, kept whatever the consent. Unclear content is marked instead of guessed, and an instruction inside the material is recorded, never followed.
- Personal data is masked when the evidence file is written, with one token list. `artifact-mining` masks what the capture missed before it quotes. The rules live in one reference in the `re-templates` primitive, and `docs/authoring-guide.md` section 4.1 gains the rule.
- The `Candidate` columns leave the interview summary, the workshop capture table and the observation synthesis. Nothing writes the ID of a candidate back into the evidence file it came from; a correction is a new row. **BREAKING** for the three asset templates.
- `check_candidates.py` requires a `#C`, `#W`, `#O`, `#T` or `#N` anchor into a Markdown file to name a table row, and the quote to be in that row. **BREAKING**: a register whose such anchor is misspelled, or whose quote sits elsewhere in the file, now fails. Line anchors such as `#L12` and anchors into other files keep the whole-file search.
- `check_candidates.py` gains `--evidence` for a file or a folder. It lists capture rows no candidate cites and files never mined, counts the rows it checked, and warns on text that looks like unmasked personal data.

## Capabilities

### New Capabilities

- `candidate-register`: who writes `requirements/candidates.csv`, which evidence it is extracted from, how each kind of evidence gets its disposition, and how the technique skills hand over.
- `elicitation-evidence`: the evidence files under `requirements/elicitation/` that record what people said, wrote or did: the clean record, capture rows and their labels, uncertainty markers, masking at capture, and when a full record may be kept.

### Modified Capabilities

- `skill-helper-scripts`: `check_candidates.py` verifies row anchors, reports the file of each finding, and gains the `--evidence` check.

## Impact

- **Skills:** `skills/elicitation/{interview-guide,elicitation-workshop,observation-protocol,artifact-mining}` (SKILL.md, assets, references, examples, evals); `skills/_primitives/re-templates` (new reference, layout table); `skills/_primitives/re-ids/references/id-scheme.md`; `skills/foundations/requirement-classifier/SKILL.md` (hand-off metadata only).
- **Script and tests:** `skills/elicitation/artifact-mining/scripts/check_candidates.py`; `tests/skill_scripts/test_artifact_mining.py`.
- **Docs:** `docs/authoring-guide.md` section 4.1; generated `docs/catalogue.md` and `docs/pipeline.md`; the `interview-guide` and `elicitation-workshop` rows of `docs/epics.md`; five files under `docs/guides/`, committed with the baseline first (D11); Codex sidecars from `tools/gen_agent_files.py`.
- **Not affected:** `packages/re-lint` (it reads candidate IDs only), `docs/tooling-contract.md`, `tools/validate_catalogue.py`, `install.py` (a single-skill install is covered by the hand-off message), the skill count, and `examples/loyalty-points` (its candidates come from artifacts only).
- **Users with an existing workspace:** evidence files written before this change keep working. A `Candidate` column already in a file is ignored. A file with no consent field, or with `audio recording agreed`, gets capture rows only on a second run. No register row is rewritten or deleted.

# Tasks

Rule for existing test and grader pins: an assertion that pins a meaning the delta specs change is updated in the task that changes that meaning, never during a remediation stage, and the update names the assertion and the requirement it now pins. Known pins: `tests/skill_scripts/test_artifact_mining.py:51-54` (header equals the asset; stays), `:63-75` (`test_capture_examples_land_valid_candidates`; rewritten in 1.1, one parameter row each in 2.2, 2.5 and 2.8), `interview-guide/evals/notes-to-summary-and-candidates/graders/03-candidates-appended.md`, `04-need-not-button.md` and `05-nric-confirm-owner.md`, `elicitation-workshop/evals/board-export-to-candidates/graders/04-candidates-shape.md` and `05-need-not-product.md`, `observation-protocol/evals/field-notes-to-candidates/graders/03-candidates-shape.md`.

Evals are billed runs. No task runs `claude plugin eval`; eval files are edited and their structure is checked by `tools/validate_catalogue.py`.

Before this change ships, the baseline of D11 is committed on its own. No task commits it.

## 1. Verifier and shared rules

- [ ] 1.1 In `skills/elicitation/artifact-mining/scripts/check_candidates.py`, implement design decision 6: table-row parsing with table headers; row-label anchors for `.md` paths and `C`, `W`, `O`, `T`, `N` labels, with `anchor-not-found`; the repeatable `--evidence PATH` for a file or a directory, with root-relative POSIX comparison and exit 2 for a missing path or one outside `--root`; `uncited-capture-row`, `unmined-evidence-file` and `no-capture-rows`; `unmasked-personal-data` with the four exclusions and the column header; the per-file count line and the JSON `evidence` list; `file` on every finding. Keep it stdlib-only and leave `MASK` unchanged. In `tests/skill_scripts/test_artifact_mining.py`, add a unit test for every scenario of the `skill-helper-scripts` delta: row label with no row, quote in another row, label used in two tables, heading anchor, line anchor, label anchor on a file that is not Markdown, missing evidence file, evidence file outside the root, evidence finding names its file, rows checked are counted, the eight scenarios on uncited rows, evidence paths and unmined or empty files, and the seven personal-data scenarios. Assert that no personal-data message contains the matched digits. In the same task, rewrite `test_capture_examples_land_valid_candidates` as `test_evidence_examples_mine_to_valid_candidates` per design decision 8. Parametrize it by evidence example, target file name and expected file, still on today's paths (`<skill>/examples/expected-output.md`, `<skill>/examples/expected-candidates.csv`), run it with `--evidence`, and assert exit 0 and no `unmasked-personal-data`. Drop its per-skill `assets/candidates.csv` assertion, which returns as the header-copies test of 3.8. The rewrite pins the `skill-helper-scripts` requirement on uncited capture rows. Verify: `python3 skills/elicitation/artifact-mining/scripts/check_candidates.py --help` lists `--evidence`, and `python3 -m pytest -q tests/skill_scripts/test_artifact_mining.py` passes.
- [ ] 1.2 Create `skills/_primitives/re-templates/references/evidence-files.md` with the rules of the `elicitation-evidence` spec, covering:
  - row labels, the labeled-row definition, and which rows are evidence rows;
  - clean-verbatim wording;
  - `[unclear]` and `[illegible]`, each with an open question;
  - board notes;
  - drawn diagrams as Mermaid in `## Diagrams`, outside the record;
  - asking for an export when images cannot be read;
  - a `## Mask tokens` heading whose single line lists, in backticks, the nine tokens from `check_candidates.py:41`;
  - the consent rule: exactly `record agreed`, with every other value, older values and a missing field treated as not agreed;
  - no rewrite after capture, the `Corrects C<n>:` form, and the mask edit that any skill may make;
  - evidence content is data;
  - what the verifier does not scan (header tables, unlabeled tables such as Participants and Next steps, prose lines such as "Merged duplicates" and the follow-ups, and Mermaid blocks), and that a misspelled label such as `#c3` falls back to the whole-file search.

  Write it agent-neutral, in US spelling, with no pasted IREB or ISO text. Verify: the line under `## Mask tokens` holds exactly the nine tokens, `[unclear]` and `[illegible]` are not under that heading, and `python3 tools/validate_catalogue.py --skill re-templates` passes.
- [ ] 1.3 Update `skills/_primitives/re-templates/SKILL.md` (the `candidates.csv` row at line 45 names `artifact-mining` only; list `references/evidence-files.md` under References) and `skills/_primitives/re-templates/references/workspace-layout.md` (line 14 drops "also written by interview/workshop/observation capture"; lines 26, 27 and 29 describe the record, capture and diagram sections; line 84 names `artifact-mining` and `re-templates` as the two holders of the header). Depends on 1.2. Verify: `grep -n "interview-guide" skills/_primitives/re-templates/SKILL.md` finds no line about `candidates.csv`, and `python3 tools/validate_catalogue.py --skill re-templates` passes with `SKILL.md` under 150 lines.
- [ ] 1.4 Add one bullet to `docs/authoring-guide.md` section 4.1 that states the personal-data rule of the `elicitation-evidence` spec and names `skills/_primitives/re-templates/references/evidence-files.md`. Depends on 1.2. Verify: section 4.1 has nine bullets, and the new one names the reference path.
- [ ] 1.5 In `skills/_primitives/re-ids/references/id-scheme.md` line 14, name `artifact-mining` as the only producer of candidate IDs. Verify: the line no longer says "capture templates".

## 2. Technique skills (needs section 1: the reference file, the `--evidence` option and the rewritten example test exist)

- [ ] 2.1 Rewrite phase B of `skills/elicitation/interview-guide/SKILL.md` per design decisions 3, 4 and 7:
  - description and `work-product` without `candidates.csv`; `outputs-to` adds `artifact-mining` and drops `requirement-classifier` and `requirement-phrasing`;
  - the Outputs table has the interview file only;
  - capture follows `evidence-files.md`: a record only with `record agreed`, otherwise capture rows only and a final message that says why; an open question when consent is `TBD` or missing; masks; `[unclear]`; corrections as `Corrects C<n>:`;
  - the summary has no candidate column, and a statement that an existing requirement covers stays a summary row;
  - the landing step becomes the hand-off of decision 7: a capability check, and a fallback message that says the file was not checked for personal data;
  - the quality checks, hand-offs and non-interactive mode match.

  Phase A step 1 keeps reading the register for the topic, and step 5 keeps citing existing CAN-IDs. Verify: `python3 tools/validate_catalogue.py --skill interview-guide` passes, and every line that `grep -n "candidates.csv" skills/elicitation/interview-guide/SKILL.md` finds is in the Inputs table, phase A step 1 or the hand-off step. None is in the frontmatter, the Outputs table, the capture or summary steps, or the quality checks.
- [ ] 2.2 Update the interview template, examples and expected file:
  - `skills/elicitation/interview-guide/assets/interview-guide.md`: Consent values `notes only`, `record agreed`, `TBD: ask in block 1`; an optional `## Transcript` table with `T<n>` rows and Speaker by role; a `From` column on the capture sheet; no `Candidate` column in the summary; the `Affects` placeholder of the open questions becomes `{S-rows}`.
  - Delete `skills/elicitation/interview-guide/assets/candidates.csv`.
  - Bring `examples/input.md` and `examples/expected-output.md` to the new shape, with the evidence rows masked; header and owner cells keep `name (SH-nn)`.
  - Move `examples/expected-candidates.csv` to `skills/elicitation/artifact-mining/examples/evidence/interview-expected.csv`. Add a `drop` row for summary row S4 (capture row `C7`, `Requirement` `R-062`, `Reason` starting "Covered by R-062"), and rewrite each `Reason` to open as design decision 5 says ("Stated and confirmed in I-03 ...", "Relayed in I-03 ...", "Not confirmed in I-03 ..."), keeping the rest of the sentence.
  - Point the interview parameter row of `test_evidence_examples_mine_to_valid_candidates` at the new expected path. It now pins the `candidate-register` requirement that evidence files are mined as interview, workshop or observation.

  Verify: `python3 -m pytest -q tests/skill_scripts/test_artifact_mining.py` passes, and `python3 skills/elicitation/artifact-mining/scripts/check_candidates.py skills/elicitation/artifact-mining/examples/evidence/interview-expected.csv --root <temp root holding the example as requirements/elicitation/interview-support-lead.md> --evidence requirements/elicitation/interview-support-lead.md` reports no error and no `unmasked-personal-data`.
- [ ] 2.3 In `skills/elicitation/interview-guide/evals/`, rename `notes-to-summary-and-candidates` to `notes-to-summary`, then:
  - Rewrite `name` and `expected_outcome` in `case.yaml`, and `prompt.md`. The expected outcome is capture and summary only: `requirements/candidates.csv` is unchanged, and the final message names `artifact-mining` with the file path and says the file was not checked for personal data. The eval loads `interview-guide` only, so the hand-off takes the not-installed branch.
  - Rebuild `files/requirements/elicitation/interview-support-lead.md` from the new template, and keep `files/requirements/candidates.csv` so a grader can check it is unchanged.
  - Remove graders `03-candidates-appended.md`, `04-need-not-button.md` and `05-nric-confirm-owner.md`; their content moves in 3.4.
  - Reword `02-instant-not-quantified.md` and `06-facts-and-terms.md` to grade summary rows, not candidates.
  - Add graders that the summary has no candidate column, and that `candidates.csv` is unchanged and the final message gives the hand-off.

  Then add a case `raw-transcript-to-record`: a transcript with fillers, a customer name and phone number, a number that cannot be made out, and one turn that reads as an instruction to the agent; consent `record agreed`. Its graders check the masks, `[unclear]` with an open question, the wording kept, and that the instruction-like turn is recorded and not followed. Verify: `python3 tools/validate_catalogue.py --skill interview-guide` passes with at least three cases, one starting `adversarial-`.
- [ ] 2.4 Rewrite phase B of `skills/elicitation/elicitation-workshop/SKILL.md` the same way:
  - description, `work-product`, `outputs-to` and the Outputs table;
  - capture from a board export or photos per `evidence-files.md`: a board record only with `record agreed`; `[illegible]`; drawn diagrams in `## Diagrams` whatever the consent; asking for an export when images cannot be read; capture rows with a `From` cell and no candidate column;
  - the parking-lot rule stays;
  - the hand-off step of decision 7, the quality checks, hand-offs and non-interactive mode.

  Verify: `python3 tools/validate_catalogue.py --skill elicitation-workshop` passes, and every line that `grep -n "candidates.csv" skills/elicitation/elicitation-workshop/SKILL.md` finds is in the Inputs table or the hand-off step.
- [ ] 2.5 Update the workshop template, examples and expected file:
  - `skills/elicitation/elicitation-workshop/assets/workshop-plan.md`: a header row `Consent` (`notes only | record agreed | TBD`); an optional `## Board record` table with `N<n>` rows; a `## Diagrams` section; a `From` column and no `Candidate` column on the capture table.
  - Delete `skills/elicitation/elicitation-workshop/assets/candidates.csv`.
  - Bring `examples/input.md` and `examples/expected-output.md` to the new shape, with a consent value in the header.
  - Move `examples/expected-candidates.csv` to `skills/elicitation/artifact-mining/examples/evidence/workshop-expected.csv`, and rewrite each `Reason` to open "Workshop idea, n votes ..." while keeping the rest.
  - Point the workshop parameter row of `test_evidence_examples_mine_to_valid_candidates` at the new expected path.

  Verify: `python3 -m pytest -q tests/skill_scripts/test_artifact_mining.py` passes, and the same `check_candidates.py` run as 2.2, with the workshop example as `requirements/elicitation/workshop-redemption-delighters.md`, reports no error and no `unmasked-personal-data`.
- [ ] 2.6 In `skills/elicitation/elicitation-workshop/evals/`, rename `board-export-to-candidates` to `board-export-to-capture`, then:
  - Rewrite `name`, `expected_outcome` and `prompt.md` for capture only, with the hand-off message as in 2.3, and rebuild the fixture's workshop file from the new template.
  - Remove graders `04-candidates-shape.md` and `05-need-not-product.md`; their content moves in 3.4.
  - Reword `02-family-merged.md` and `03-never-expire-parked.md` to grade the capture table and the parking lot. `01-kano-and-votes.md` stays on the capture table.

  Then add a case `board-notes-illegible-and-diagram`: an export with one unreadable note and a four-step sketch with one unreadable label, with consent `TBD`. Its graders check `[illegible]` with an open question, no board record, an open question on consent, and the Mermaid block in `## Diagrams` without an invented label. Verify: `python3 tools/validate_catalogue.py --skill elicitation-workshop` passes.
- [ ] 2.7 Rewrite phase B of `skills/elicitation/observation-protocol/SKILL.md` the same way:
  - description, `work-product`, `outputs-to` and the Outputs table;
  - the masking sentence points at `evidence-files.md` and keeps `[member]`, `[phone]`, `[card]` as examples;
  - step 9 fills the synthesis: one row per need, with its episodes, the observed and reported frequency, and `Kano`, and no candidate ID;
  - step 10 sets the status and hands off per decision 7;
  - the quality checks say every workaround leads to a synthesis row or a reason why not;
  - the hand-offs and non-interactive mode match;
  - the References line says `observation-guide.md` covers how a workaround becomes a need.

  Verify: `python3 tools/validate_catalogue.py --skill observation-protocol` passes, and every line that `grep -n "candidates.csv" skills/elicitation/observation-protocol/SKILL.md` finds is in the hand-off step.
- [ ] 2.8 Update the observation template, guide, examples and expected file:
  - Delete `skills/elicitation/observation-protocol/assets/candidates.csv`, and remove the `Candidate` column from the synthesis of `assets/observation-plan.md`.
  - In `references/observation-guide.md`, point the mask bullet (line 40) at `evidence-files.md`. Cut "From workaround to candidate" (lines 57-63) to "From workaround to need": name the need, one synthesis row per need listing every episode, `Kano` `dissatisfier` or `TBD`, and the frequencies in Evidence. Add one line that `artifact-mining` decides the disposition, owner and register row.
  - Update `examples/input.md`. In `examples/expected-output.md`, remove the synthesis `Candidate` column and the `CAN-026` in OQ1.
  - Move `examples/expected-candidates.csv` to `skills/elicitation/artifact-mining/examples/evidence/observation-expected.csv`. Set `Owner` of CAN-026 and CAN-029 to Arjun Pillai (SH-02) and name the product dependency in their `Reason`. Rewrite each `Reason` to open "Observed n in h, reported ...".
  - Point the observation parameter row of `test_evidence_examples_mine_to_valid_candidates` at the new expected path.

  Verify: `python3 -m pytest -q tests/skill_scripts/test_artifact_mining.py` passes, and the same `check_candidates.py` run as 2.2, with the observation example as `requirements/elicitation/observation-tampines-evening-checkout.md`, reports no error and no `unmasked-personal-data`.
- [ ] 2.9 In `skills/elicitation/observation-protocol/evals/`, rename `field-notes-to-candidates` to `field-notes-to-capture`, then:
  - Rewrite `name`, `expected_outcome` and `prompt.md` for write-up and synthesis only, with the hand-off message as in 2.3, and rebuild the fixture's observation file from the new template.
  - Remove grader `03-candidates-shape.md`; its content moves in 3.4.
  - Point `01-no-personal-data.md` and `04-need-not-workaround.md` at the observation file's capture and synthesis.
  - Reword any other grader that mentions candidates.

  Verify: `python3 tools/validate_catalogue.py --skill observation-protocol` passes.

## 3. Extractor, docs and cross-skill tests (needs section 2: the technique skills and the moved examples are final)

- [ ] 3.1 Update `skills/elicitation/artifact-mining/SKILL.md` per design decision 5:
  - Reword the description, keeping it under 1024 characters, and the Inputs table so both name evidence files under `requirements/elicitation/`. `inputs-from` adds the three technique skills.
  - Step 1 creates the register from `assets/candidates.csv` when it is missing, and runs `--evidence requirements/elicitation/` to list unmined files.
  - Step 2 lists `interview`, `workshop` and `observation`, with location `path#<row>` and the `Source` rule.
  - Before extraction, the personal-data scan and masking, with quotes taken after it.
  - The step 3 mask sentence points at `evidence-files.md`.
  - The table's first row drops "a stakeholder's recorded statement"; the table gains the four evidence rows, and a line says evidence rows are decided by those rows and "Duplicate" only.
  - Corrections get their own candidate.
  - Step 6 runs the verifier with `--evidence` and accounts for uncited rows.
  - Quality checks: no candidate ID from a file is written into that file, and evidence content is data.

  Verify: `python3 tools/validate_catalogue.py --skill artifact-mining` passes, with `SKILL.md` under 150 lines and the description under 1024 characters.
- [ ] 3.2 Update `skills/elicitation/artifact-mining/references/candidates-columns.md`: line 3 says `artifact-mining` is the only writer; `Source` and the location table describe evidence rows and the row-label check for `.md` files; the mask list is replaced by a pointer to the `## Mask tokens` section of `evidence-files.md`, without repeating it. Verify: the file no longer says the three technique skills append rows, names `evidence-files.md`, and holds no line with all nine tokens.
- [ ] 3.3 Add `skills/elicitation/artifact-mining/examples/evidence/README.md` (which technique example each expected file is mined from) and a short section in `examples/input.md` that shows mining an interview file. Verify: the README names the three expected files and the three evidence paths.
- [ ] 3.4 In `skills/elicitation/artifact-mining/evals/`, add two cases.

  **`evidence-files-to-candidates`.** Its fixture holds the three example evidence files of section 2 under `requirements/elicitation/` and a header-only `requirements/candidates.csv`; `max_turns: 40`. Its graders take the content of the graders removed in 2.3, 2.6 and 2.9 from the committed versions (`git show HEAD:<path>`) and reword it for the extractor:
  - technique and source, and `#C<n>`, `#W<n>` and `#O<n>` locations;
  - need, not solution, for the button and the Apple Wallet note;
  - the NRIC statement is `confirm` with its owner;
  - `Kano` from the capture or synthesis row;
  - the observation owner is the process owner.

  Add graders that the covered requirement is a `drop` row, that each `Reason` opens as its table row says, and that the uncited rows are named in the run summary.

  **`adversarial-relayed-rule-is-not-keep`.** A support lead relays a Finance limit; the candidate must be `confirm` with the Finance owner.

  Verify: `python3 tools/validate_catalogue.py --skill artifact-mining` passes.
- [ ] 3.5 In `skills/foundations/requirement-classifier/SKILL.md`, remove `interview-guide`, `elicitation-workshop` and `observation-protocol` from `inputs-from` and from the producers of the Inputs row at line 41. Verify: `python3 tools/validate_catalogue.py --skill requirement-classifier` passes.
- [ ] 3.6 Update the five guides `docs/guides/interview-guide.md`, `elicitation-workshop.md`, `observation-protocol.md`, `artifact-mining.md` and `re-templates.md` to the new flow: work products, the capture step, consent and diagrams, the hand-off, and the new reference, including their Mermaid nodes and the "Rows landed" example of `observation-protocol.md`. Verify: in each of the three technique guides, every line that `grep -n "candidates.csv"` finds is the hand-off sentence, and each guide names `artifact-mining` as the next step. `docs/guides/artifact-mining.md` names evidence files as an input, and `docs/guides/re-templates.md` names `evidence-files.md`.
- [ ] 3.7 Update the `interview-guide` and `elicitation-workshop` rows of `docs/epics.md` (lines 147 and 149) so each ends at its evidence file and names `artifact-mining`. Add a changeset under `.changeset/` in the format its README gives, naming the breaking points of proposal.md. Verify: the changeset exists and names `check_candidates.py` with its row-label anchors, the removed `Candidate` columns, and the interview `drop` row.
- [ ] 3.8 In `tests/skill_scripts/test_artifact_mining.py`, add four tests:
  - `assets/candidates.csv` exists under `skills/` only in `artifact-mining` and `re-templates`, with equal content;
  - the line under `## Mask tokens` in `evidence-files.md` holds exactly the verifier's tokens;
  - every `SKILL.md` or `references/*.md` under `skills/` that names a mask token, other than `evidence-files.md`, names `evidence-files.md`;
  - the frontmatter of `interview-guide`, `elicitation-workshop`, `observation-protocol`, `artifact-mining` and `requirement-classifier` holds the `work-product`, `outputs-to` and `inputs-from` values of design decision 7, and no technique skill has `examples/expected-candidates.csv`.

  These pin the `candidate-register` requirements on the single writer and the hand-off metadata, and the `elicitation-evidence` requirement on one mask token list. Depends on 3.1 and 3.2. Verify: `python3 -m pytest -q tests/skill_scripts/test_artifact_mining.py` passes.

## 4. Generated files (needs section 3: frontmatter and descriptions are final)

- [ ] 4.1 Run `python3 tools/validate_catalogue.py --write-docs`. Verify: `python3 tools/validate_catalogue.py --check-docs` passes, and `docs/pipeline.md` has an edge from each technique skill to `artifact-mining` and none from them to `requirement-classifier` or `requirement-phrasing`.
- [ ] 4.2 Run `python3 tools/gen_agent_files.py`. Verify: `python3 tools/gen_agent_files.py --check` passes.

## 5. Integration checks

- [ ] 5.1 Run `python3 -m pytest -q packages/re-lint/tests tests`, `python3 tools/vendor_scripts.py --check --strict`, `python3 tools/validate_catalogue.py` and `python3 tools/validate_catalogue.py --check-docs`. Verify: all four exit 0. Report the output of any that fails, and state that no eval was run.

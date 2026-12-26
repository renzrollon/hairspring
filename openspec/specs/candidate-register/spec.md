# candidate-register Specification

## Purpose
Defines who writes `requirements/candidates.csv`, which evidence a candidate is extracted from, how each kind of evidence gets its disposition, and how the elicitation technique skills hand their evidence over. One skill extracts, so one set of rules decides what survives.

## Requirements

### Requirement: One skill writes the candidate register
`artifact-mining` SHALL be the only skill whose procedure appends rows to `requirements/candidates.csv`. `interview-guide`, `elicitation-workshop` and `observation-protocol` MUST NOT name `requirements/candidates.csv` in their `work-product` metadata or their Outputs table, and MUST NOT ship `assets/candidates.csv` or an example candidate file.

#### Scenario: Technique skill work product
- **WHEN** the frontmatter of `skills/elicitation/interview-guide/SKILL.md` is read
- **THEN** `work-product` names `requirements/elicitation/interview-<role>.md` and nothing else

#### Scenario: Header template copies
- **WHEN** `skills/` is searched for `assets/candidates.csv`
- **THEN** it is found in `artifact-mining` and in the `re-templates` primitive only, and the two files are identical

### Requirement: Technique skills hand the evidence file to artifact-mining
Each of the three technique skills SHALL end its capture phase by setting the evidence file's status and naming `artifact-mining` as the next skill, with the path of the evidence file. It SHALL run `artifact-mining` on that file when that skill is installed and its Inputs table names evidence files under `requirements/elicitation/`.

#### Scenario: Extractor installed
- **WHEN** `interview-guide` finishes its capture phase and `artifact-mining` is installed and reads evidence files
- **THEN** `artifact-mining` runs on the interview file, and the final message lists the candidate IDs it wrote

### Requirement: The hand-off says when the extractor cannot run
When `artifact-mining` is not installed, or its Inputs table names no evidence files, the technique skill SHALL NOT run it. It MUST tell the user to install or update `artifact-mining` and run it on the evidence file's path, and MUST say that the file has not yet been checked for unmasked personal data.

#### Scenario: Extractor not installed
- **WHEN** `elicitation-workshop` finishes its capture phase and `artifact-mining` is not installed
- **THEN** no row is added to `requirements/candidates.csv`, and the final message names `artifact-mining` and the workshop file path as the next step and says the file was not checked for personal data

#### Scenario: Older extractor installed
- **WHEN** `observation-protocol` finishes its capture phase and the installed `artifact-mining` has no evidence files in its Inputs table
- **THEN** it does not run it, and the final message asks the user to update `artifact-mining` and names the observation file path

### Requirement: Hand-off metadata routes candidates through artifact-mining
The `outputs-to` metadata of the three technique skills MUST name `artifact-mining` and MUST NOT name `requirement-classifier` or `requirement-phrasing`. The `inputs-from` metadata of `artifact-mining` MUST name the three technique skills, and that of `requirement-classifier` MUST NOT name them.

#### Scenario: Generated pipeline
- **WHEN** `python3 tools/validate_catalogue.py --write-docs` runs
- **THEN** `docs/pipeline.md` holds an edge from each technique skill to `artifact-mining`, and no edge from a technique skill to `requirement-classifier` or `requirement-phrasing`

### Requirement: Evidence files are mined as interview, workshop or observation
`artifact-mining` SHALL accept an evidence file under `requirements/elicitation/` as an artifact. Each candidate from it MUST carry the `Technique` that matches the file (`interview`, `workshop` or `observation`), a `Location` made of the file path, `#` and the label of the row quoted, and a `Quote` taken from that row. `Source` MUST be the interview ID for an interview, and otherwise the file name without `.md`, a space and the session's ISO date.

#### Scenario: Interview capture row
- **WHEN** `artifact-mining` mines `requirements/elicitation/interview-support-lead.md` of interview `I-03` and capture row `C4` states a need
- **THEN** the candidate has `Technique` `interview`, `Source` `I-03`, `Location` `requirements/elicitation/interview-support-lead.md#C4` and a `Quote` found in row `C4`

#### Scenario: Workshop source
- **WHEN** `artifact-mining` mines `requirements/elicitation/workshop-redemption-delighters.md` of a workshop held on 2026-11-12
- **THEN** each candidate has `Technique` `workshop` and `Source` `workshop-redemption-delighters 2026-11-12`

### Requirement: Evidence rows are decided by the evidence part of the table
`artifact-mining` SHALL set the disposition of a candidate from an evidence file by the evidence rows of its disposition table and its "Duplicate" row only. The rows for artifacts do not apply, and a stakeholder's recorded statement is not an authoritative source under the table's first row. The "Duplicate" row MUST be applied first: a statement that an existing requirement or candidate covers is `drop`, whatever the evidence rows would give it.

#### Scenario: Recorded statement of a stakeholder
- **WHEN** a support lead's statement in an interview file was not confirmed in the read-back
- **THEN** the candidate is `confirm`, even though the statement is recorded and nothing contradicts it

#### Scenario: Relayed rule that a requirement covers
- **WHEN** the support lead relays Finance's rule that adjustments above 5,000 points need a second approver, and `R-062` already states that rule
- **THEN** the candidate is `drop` with `Requirement` `R-062` and a `Reason` that starts with "Covered by R-062", not `confirm`

### Requirement: Disposition follows the kind of evidence
An interview statement SHALL be `keep` only when the interviewee stated it within their own authority and it was confirmed in the interview; otherwise it is `confirm` with the owner whose authority it is. A workshop idea is `confirm` with the decision owner. An observed workaround or dissatisfier is `confirm` with the process owner, one candidate per synthesis row, with `Kano` from that row. Each `Reason` MUST open as its table row says.

#### Scenario: Statement within the speaker's authority
- **WHEN** the customer support lead states how support handles a dispute and confirms it in the read-back of interview `I-03`
- **THEN** the candidate is `keep`, and `Reason` starts with "Stated and confirmed in I-03" and names the role

#### Scenario: Rule relayed from another owner
- **WHEN** the customer support lead states an approval limit that Finance sets
- **THEN** the candidate is `confirm` with the Finance owner in `Owner`

#### Scenario: Workshop idea
- **WHEN** a workshop capture row holds an idea with the Kano tag `delighter`
- **THEN** the candidate is `confirm` with the workshop's decision owner in `Owner` and `Kano` `delighter`

#### Scenario: Observed workaround
- **WHEN** an observation capture row records a workaround seen 3 times in 4 hours and reported as daily in the debrief
- **THEN** the candidate is `confirm` with the process owner in `Owner`, `Kano` is `dissatisfier`, and `Reason` gives the observed and the reported frequency

#### Scenario: Debrief shows nobody minds
- **WHEN** the synthesis row of an observed workaround is tagged `TBD` because the debrief says the staff do not mind it
- **THEN** the candidate's `Kano` is `TBD`

#### Scenario: Need that depends on a product rule
- **WHEN** an observed need depends on a rule the product owner sets
- **THEN** the candidate is still `confirm` with the process owner in `Owner`, and `Reason` names the product owner or the rule it depends on

### Requirement: Personal data is masked before quotes are taken
Before extracting from an evidence file, `artifact-mining` SHALL run `check_candidates.py --evidence` on it. For each `unmasked-personal-data` warning it MUST read the row: if the row holds personal data, it replaces the data with a mask token in that row, showing the edit first in interactive mode, and masks the same data in the `Quote` of every register row that already quotes it; if not, its run summary names the row as a false positive. It MUST take quotes from the file only after this step.

#### Scenario: Phone number left in a capture row
- **WHEN** the scan reports `unmasked-personal-data` of kind `digits` for row `C6`, and the digits are a customer's phone number
- **THEN** `C6` holds `[phone]` before any candidate quotes it, and the candidate's `Quote` matches the masked row

#### Scenario: Ticket number flagged
- **WHEN** the scan flags row `C2`, whose digits are an internal ticket number
- **THEN** the row is not edited, and the run summary names `C2` as a false positive

### Requirement: A correction gets its own candidate
When a capture row starts with `Corrects` and the label of another capture row, such as `Corrects C4:`, `Corrects W2:` or `Corrects O3:`, `artifact-mining` SHALL extract a candidate from the correcting row, and its `Reason` MUST name the candidate that cites the corrected row, if any, as superseded. It MUST NOT edit the earlier candidate; its run summary lists it under its owner for a decision.

#### Scenario: Interviewee corrects a limit
- **WHEN** `C12` reads "Corrects C4: the limit is 3,000 points, not 5,000" and `CAN-031` cites `#C4`
- **THEN** a new candidate cites `#C12` with a `Reason` that says it supersedes `CAN-031`, `CAN-031` is unchanged, and the run summary lists `CAN-031` under its owner

### Requirement: A covered statement is recorded as a drop
A statement in an evidence file that an existing requirement already covers SHALL become a candidate with `Disposition` `drop`, the requirement ID in `Requirement`, and a `Reason` that starts with "Covered by", for every technique. A fact, a glossary term and an idea in the parking lot MUST NOT become a candidate.

#### Scenario: Interview confirms an existing requirement
- **WHEN** an interview capture row confirms what `R-012` already states
- **THEN** one candidate cites that row with `Disposition` `drop` and `Requirement` `R-012`, and the interview file is not edited

#### Scenario: Parked idea
- **WHEN** a workshop idea sits in the parking lot because it is outside the objective
- **THEN** no candidate cites it

### Requirement: A candidate states the need, not the solution
The `Statement` of a candidate from an evidence file SHALL state the need in domain words. A product, tool, screen element or workaround that a speaker named MUST NOT appear in the `Statement`; it stays in the `Quote`.

#### Scenario: Product named on a note
- **WHEN** a board note reads "add it to Apple Wallet"
- **THEN** the candidate's `Statement` describes the need to present the membership without opening the app, and the product name appears only in `Quote`

### Requirement: Every capture row is accounted for
After mining an evidence file, `artifact-mining` SHALL run `check_candidates.py` with `--evidence` for that file. For each capture row reported as uncited, its run summary MUST name the row and say whether it is a fact, a term, a solution idea without a stated need, parked, or merged into another candidate. Without Python it MUST make the same list by hand.

#### Scenario: Fact row
- **WHEN** capture row `C7` is a fact about ticket volume and no candidate cites it
- **THEN** the run summary lists `C7` as a fact

### Requirement: The extractor finds unmined files and works in a new workspace
Before its first check, `artifact-mining` SHALL create `requirements/candidates.csv` from `assets/candidates.csv` when the file is missing. At the start of a run, when `requirements/elicitation/` exists, it MUST check that folder with `--evidence` and list every file reported as `unmined-evidence-file`. When the folder does not exist, it MUST skip that check and mine as before.

#### Scenario: Workspace without elicitation files
- **WHEN** `artifact-mining` mines a legacy procedure in a workspace that has no `requirements/elicitation/` folder
- **THEN** it runs no `--evidence` check at the start, and the run does not stop on exit code 2

#### Scenario: New workspace
- **WHEN** `artifact-mining` runs on an interview file and `requirements/candidates.csv` does not exist
- **THEN** it creates the file with the header only, and the evidence check runs before any candidate is written

#### Scenario: Hand-off that never finished
- **WHEN** a workshop file has capture rows and no register row cites any of them
- **THEN** the next `artifact-mining` run lists that file as unmined at its start

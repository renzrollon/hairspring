# Input: legacy points posting (loyalty-points sample)

The user's prompt: "Mine the legacy points-posting procedure for candidate requirements. Check it against the programme terms."

`examples/input/` stands for the repository root. It holds:

| File | Source | Technique |
| --- | --- | --- |
| `legacy/loyalty/sp_post_points.sql` | S-04 Legacy loyalty module: stored procedures and nightly batch scripts | system-archaeology |
| `docs/programme-terms-v3-excerpt.md` | S-01 Harbourline Rewards programme terms, draft v3 | document-analysis (used here to back or contradict the legacy rules) |

`requirements/sources.csv` (not reproduced here) registers S-01 and S-04; `requirements/candidates.csv` does not exist yet, so IDs start at CAN-001. Stakeholders are those of `examples/loyalty-points/BRIEF.md`.

The expected output is `expected-output.csv` (the new `requirements/candidates.csv`) and the summary shown to the user (`expected-output.md`). Check it with:

```bash
python3 scripts/check_candidates.py examples/expected-output.csv --root examples/input
```

## Mining an interview file

The same skill mines the evidence file a technique skill hands over. After `interview-guide` captures interview I-03, the workspace holds `requirements/elicitation/interview-support-lead.md` (the interview example's `expected-output.md`) and `requirements/candidates.csv` with CAN-001 to CAN-008.

> "Mine requirements/elicitation/interview-support-lead.md for candidates."

The run:

1. Step 1 checks `requirements/elicitation/` with `--evidence` and lists the interview file as unmined.
2. Step 3 scans the file for personal data before any quote is taken. The capture rows already hold `[name]` for the people named, so nothing is masked.
3. Steps 4 and 5 give one candidate per stated need, with `Technique` `interview`, `Source` `I-03` and a `Location` such as `requirements/elicitation/interview-support-lead.md#C3`. `C7` restates R-062, so its candidate is `drop` with `Requirement` `R-062`, although Finance's rule was relayed.
4. Step 7 runs the verifier with `--evidence requirements/elicitation/interview-support-lead.md`. It names `C1`, `C2`, `C6`, `C11` and `C12` as uncited; the run summary gives each as a fact or a term.

The expected rows are `evidence/interview-expected.csv`; `evidence/README.md` lists all three technique examples and how to check them.

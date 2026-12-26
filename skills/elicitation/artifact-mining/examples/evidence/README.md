# Mining the technique skills' evidence files

Each expected file here is the set of candidates `artifact-mining` writes when it mines one evidence file. The evidence files are the expected outputs of the three technique skills, placed in a workspace under `requirements/elicitation/`. The candidate IDs continue the sample's register: CAN-001 to CAN-008 existed before the interview.

| Expected candidates | Mined from (technique example) | Evidence path in the workspace | Technique |
| --- | --- | --- | --- |
| `interview-expected.csv` | `skills/elicitation/interview-guide/examples/expected-output.md` | `requirements/elicitation/interview-support-lead.md` | `interview` |
| `workshop-expected.csv` | `skills/elicitation/elicitation-workshop/examples/expected-output.md` | `requirements/elicitation/workshop-redemption-delighters.md` | `workshop` |
| `observation-expected.csv` | `skills/elicitation/observation-protocol/examples/expected-output.md` | `requirements/elicitation/observation-tampines-evening-checkout.md` | `observation` |

What the three show:

- **Interview (I-03).** `C3`, `C4`, `C5` and `C8` are within the support lead's own authority and confirmed in the read-back, so `keep`. `C9` is relayed from the data protection officer and `C10` was not read back, so `confirm`. `C7` is relayed from Finance but R-062 already covers it; "Duplicate" is applied first, so CAN-030 is `drop` with `Requirement` `R-062`. `C5` asks for a button; the candidate states the need behind it. `C1`, `C2`, `C6` and `C11` are facts and `C12` is a term, so no candidate cites them; the run summary names them.
- **Workshop.** Every capture row `W1` to `W10` is a `confirm` with the decision owner, Mei Tan (SH-01), and the `Kano` of its row. `W10` names a product; the candidate states the need. The parked idea is not a candidate.
- **Observation.** One candidate per synthesis row, citing its first episode, `confirm` with the process owner, Arjun Pillai (SH-02), and the `Kano` of the synthesis row. CAN-026 and CAN-029 name the product rule they depend on in `Reason`.

Check one of them (the interview here) from the repository root:

```bash
root=$(mktemp -d) && mkdir -p "$root/requirements/elicitation"
cp skills/elicitation/interview-guide/examples/expected-output.md "$root/requirements/elicitation/interview-support-lead.md"
python3 skills/elicitation/artifact-mining/scripts/check_candidates.py \
  skills/elicitation/artifact-mining/examples/evidence/interview-expected.csv \
  --root "$root" --evidence requirements/elicitation/interview-support-lead.md
```

It reports no error and lists the five uncited capture rows as info.

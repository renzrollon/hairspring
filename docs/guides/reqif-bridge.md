# Guide: `reqif-bridge`

| Stage | Invocation | Priority | Work product |
| --- | --- | --- | --- |
| Integration | user (you start it with `/reqif-bridge`; Claude Code plugin: `/re-skills:reqif-bridge`; Codex: `$reqif-bridge`). Argument hint: `[export [--ids R-001,R-002] [--title TEXT] \| import FILE]` | P2 | `requirements/exports/<name>.reqif`, `requirements/exports/import-diff-<date>.md` |

Skill definition: [`skills/integration/reqif-bridge/SKILL.md`](../../skills/integration/reqif-bridge/SKILL.md)

## What it does

It exports `requirements/requirements.csv` as a ReqIF 1.2 file that a customer's DOORS, Polarion or Jama can import. When the customer returns an annotated file, it brings the edits back as a requirement-level diff. There is one `SPEC-OBJECT` per requirement, with the R-ID as `IDENTIFIER`, so round-trips match cleanly. Customer edits reach the register only through `import --diff`, then `--apply` after you review each row. Nothing is deleted.

## When to use it

- A customer, vendor or tender asks for ReqIF (`.reqif` or `.reqifz`).
- You say "export for DOORS", "send the requirements to Polarion" or "merge the customer's comments back".
- A contract baseline must be exchanged with another requirements management tool.

**Skip it** when the customer needs rich text, enumerations, chapters, relations or `.reqifz` attachments preserved. The minimal bridge exports plain strings only; read `references/limitations.md` and use the strictdoc `reqif` library.

| Instead, when... | Use |
| --- | --- |
| You hand requirements to a coding agent | [`to-openspec`](to-openspec.md) |
| You want tracker tickets | [`issue-sync`](issue-sync.md) |
| Procurement needs a readable document | [`spec-assembler`](spec-assembler.md) |

## Why use it

- **The register stays the source of truth.** Every accepted change is a decision someone made, not a side effect of an import.
- **Round-trips match.** The R-ID is the `IDENTIFIER`, so the diff tells a changed row from a new one.
- **Dropped rows are told apart from unsent rows.** The diff compares against the matching export, so `missing-object` and `not exported` are different.
- **Bad values are held back.** A Status outside the schema enums, such as `Accepted`, is never written.
- **Agreed requirements are protected.** A text change on an `agreed` row goes through a change request, or the row moves to `proposed`.

## How to use it

1. Run `/reqif-bridge export --ids R-040,R-041,R-085 --title "Voucher redemption"`. The agent asks which tool receives the file and what the customer will change. For a contract exchange, cut a [`baseline`](baseline.md) first.
2. Select the rows. The default advice is to send `agreed` and `proposed` rows and leave out `draft`, `rejected` and `withdrawn`. Always pass `--ids`: without it, drafts go out too.
3. Export:

   ```sh
   re-lint reqif export --out requirements/exports/voucher-redemption-2026-11-03.reqif --ids R-040,R-041,R-085 --title "Voucher redemption"
   ```

4. The agent validates the file (`reqif validate --use-reqif-schema`, if the strictdoc package is installed) and fills a hand-over note for the customer's tool admin.
5. When the file comes back, import as a diff. Nothing is written to the register, and exit code 1 means the file differs:

   ```sh
   re-lint reqif import vendor-return.reqif --diff > requirements/exports/import-diff-2026-11-12.md
   ```

6. Decide each row with the owner, using the recommendation per class (changed text, invalid value, new object, missing object).
7. If you accepted every applicable row, run `re-lint reqif import vendor-return.reqif --apply` (add `--cr CR-nnn` for an approved change request). Otherwise apply the accepted rows by hand. Then run the linter on the changed rows.

```mermaid
flowchart LR
  A["requirements.csv"] --> B["re-lint reqif export"]
  B --> C[".reqif file"]
  C --> D["Customer tool:<br/>DOORS, Polarion, Jama"]
  D --> E["Annotated .reqif"]
  E --> F["import --diff"]
  F --> G["Review each row"]
  G --> H["import --apply<br/>or apply by hand"]
  H --> A
```

## Example (loyalty-points sample)

**Export, 2026-11-03.** Wei Jie Chua (SH-08) sends R-040, R-041 and R-085 to the POS vendor (SH-09), who reviews them against TillPoint v2.2. R-043 is a draft and is not sent. The file has 3 `SPEC-OBJECT`s and 8 string attributes.

**Import, 2026-11-12.** The vendor's tool turned `Text` into rich text, added a `Vendor comment` attribute, set R-085's Status to `Accepted`, added a requirement of its own and left R-040 out.

| # | ID | Class | Recommendation |
| --- | --- | --- | --- |
| 1 | R-041 | changed-text | R-041 is agreed: raise a change request with `/change-impact` (owner SH-01, plus SH-09). The vendor wants the voucher expiry date in the response. If accepted, `--apply` sets Status=proposed, or pass `--cr CR-nnn` once approved |
| 2 | R-085 | invalid-value | Not written: 'Accepted' is not a Status value. Ask the vendor what it means; keep Status=agreed |
| 3 | new object | new-object | Candidate R-086 as a `draft`, Source `reqif:vendor-return.reqif#_9c4f...`; log each voucher validation request |
| 4 | R-040 | missing-object | Never deleted. Ask whether the vendor left it out on purpose (it concerns the mobile app, not the POS) |

The report also lists 2 `unmapped-attribute` rows (the vendor comments) and 3 `xhtml-flattened` rows as read only. Nothing is written to `requirements.csv` until each row has a decision.

Full example: [`skills/integration/reqif-bridge/examples/`](../../skills/integration/reqif-bridge/examples/)

## What comes next

- [`requirements-review`](requirements-review.md) on the rows the import changed or added.
- [`change-impact`](change-impact.md) for accepted changes to agreed requirements, and [`conflict-detector`](conflict-detector.md) when a customer edit contradicts another requirement.
- Feeds back to [`requirement-phrasing`](requirement-phrasing.md) for customer text that fails lint, and to [`baseline`](baseline.md): cut one before every export so each exchanged set is a named version.

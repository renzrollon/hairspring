# reqif-exchange Specification

## Purpose
`re-lint reqif` (vendored into skills as `scripts/reqif_bridge.py`) exchanges the requirement register with DOORS, Polarion, Jama and other ReqIF tools. `export` writes `<workspace>/requirements.csv` as a minimal ReqIF 1.2 document; `import` reads a `.reqif` or `.reqifz` file, prints a requirement-level diff against the register, and with `--apply` merges accepted changes without ever deleting a row. This spec records the behavior implemented in `packages/re-lint/src/re_lint/reqif_io.py` and covered by `packages/re-lint/tests/test_reqif.py`.

## Requirements
### Requirement: ReqIF 1.2 export shape
`reqif export` SHALL write a ReqIF document in the namespace `http://www.omg.org/spec/ReqIF/20110401/reqif.xsd` containing: a header (`COMMENT` naming the source register, `CREATION-TIME`, `REQ-IF-TOOL-ID`, `REQ-IF-VERSION` 1.0, `SOURCE-TOOL-ID`, `TITLE`); one `DATATYPE-DEFINITION-STRING` with `MAX-LENGTH` at least 32000; exactly one `SPEC-OBJECT-TYPE` with one `ATTRIBUTE-DEFINITION-STRING` per CSV column, in column order, whose `LONG-NAME` is the column name and whose `IDENTIFIER` is `rs-ad-<column>`; one `SPEC-OBJECT` per exported requirement whose `IDENTIFIER` is the requirement ID; and one `SPECIFICATION` whose `SPEC-HIERARCHY` children reference every object in register order. Empty cells SHALL NOT be written as attribute values. Every `IDENTIFIER` in the document SHALL be unique.

#### Scenario: Export structure
- **WHEN** a register with columns `ID, Type, Text, Source, Priority, Status, Rationale, Title` and rows `R-001`, `R-002`, `R-003` is exported
- **THEN** the attribute definitions' `LONG-NAME`s equal those columns, the `SPEC-OBJECT` identifiers are `R-001`, `R-002`, `R-003`, and the specification hierarchy references them in that order

#### Scenario: Empty cells are left out
- **WHEN** `R-003` has an empty `Title`
- **THEN** its `SPEC-OBJECT` has no attribute value referencing `rs-ad-Title`

### Requirement: Export row selection
Export SHALL consider only register rows whose `ID` matches the schema's requirement ID pattern. Without `--ids`, rows with Status `withdrawn` or `rejected` SHALL be left out. `--ids` SHALL accept space-separated values and comma lists and SHALL export exactly the named rows, in register order, including withdrawn or rejected ones. The system SHALL exit with code 2 when the register has no rows, when `--ids` names an unknown ID, when nothing is left to export, or when an exported ID is not an XML NCName (it must start with a letter or `_`).

#### Scenario: Retired rows skipped by default
- **WHEN** `R-004` is withdrawn and the register is exported without `--ids`
- **THEN** `R-004` is not in the file, and exporting with `--ids R-004` produces a file holding only `R-004`

#### Scenario: Subset keeps register order
- **WHEN** the export runs with `--ids R-003,R-001`
- **THEN** the objects appear as `R-001`, `R-003`

#### Scenario: Refused IDs
- **WHEN** `--ids R-404` names an unknown ID, or the schema's requirement IDs start with a digit (`9-001`)
- **THEN** the exit code is 2, and for the digit case stderr mentions `NCName`

### Requirement: Export options and determinism
`--out FILE` SHALL set the output path; the default SHALL be `<workspace>/exports/requirements.reqif` (parent folders created) and `-` SHALL write the document to stdout. `--title TEXT` SHALL set the header `TITLE` and the specification `LONG-NAME`; the default SHALL be `<repo folder name> requirements`. `--timestamp ISO` SHALL set `CREATION-TIME` and every `LAST-CHANGE` as UTC with a `Z` suffix (a bare date means midnight UTC; default is now); a value that is not ISO 8601 SHALL exit with code 2. Two exports of the same register with the same timestamp SHALL be byte-identical. When writing to a file, the system SHALL print `wrote <file> (<n> requirements, <m> attributes; <status> <count>, ...)`.

#### Scenario: Deterministic output
- **WHEN** the same register is exported twice with `--timestamp 2026-11-03T10:00:00Z`
- **THEN** both files are byte-identical

#### Scenario: Title, stdout and date-only timestamp
- **WHEN** the export runs with `--title Tender`, or with `--out - --timestamp 2026-11-03`
- **THEN** the header `TITLE` is `Tender`, or stdout starts with `<?xml version="1.0" encoding="UTF-8"?>` and contains `2026-11-03T00:00:00Z`

#### Scenario: Bad timestamp
- **WHEN** `--timestamp yesterday` is given
- **THEN** the exit code is 2

### Requirement: Import parsing and safety
`reqif import FILE` SHALL read a `.reqif` file, or the alphabetically first `.reqif` member of a zip archive (`.reqifz`). The system SHALL refuse, with exit code 2, any document whose first 64 KiB contain `<!DOCTYPE` or `<!ENTITY` (case-insensitive), an archive with no `.reqif` member or with a member larger than 200,000,000 bytes, XML that is not well-formed, a root element other than `REQ-IF`, a document with no `SPEC-OBJECT`, and a missing file. Attribute values of type STRING, INTEGER, REAL, BOOLEAN and DATE SHALL be read from `THE-VALUE`; XHTML SHALL be flattened to one line of text; ENUMERATION SHALL be read as the enum values' `LONG-NAME`s joined by spaces.

#### Scenario: DOCTYPE refused
- **WHEN** the file starts with `<!DOCTYPE REQ-IF>` or declares an entity
- **THEN** stderr contains `<!DOCTYPE` and the exit code is 2

#### Scenario: Malformed or foreign documents
- **WHEN** the file is not well-formed, has root `<SPEC/>`, or is a `REQ-IF` with no objects
- **THEN** stderr contains `not well-formed`, `not a ReqIF document` or `no SPEC-OBJECT found` and the exit code is 2

#### Scenario: Archive input
- **WHEN** an unchanged export is zipped as `bundle.reqifz` and imported
- **THEN** the exit code is 0 and every exported requirement counts as unchanged

#### Scenario: XHTML flattening
- **WHEN** an XHTML value is `<div>A<br/>B <ul><li>c</li><li>d</li></ul>  e</div>`
- **THEN** the flattened text is `A B c d e`

### Requirement: Attribute and object mapping
The system SHALL map each attribute definition's `LONG-NAME` to a register column case-insensitively, with `ReqIF.ForeignID` mapping to `ID`, `ReqIF.Text` to `Text` and `ReqIF.Name` to `Title`. An object SHALL be treated as a requirement when its `IDENTIFIER`, or else its mapped `ID` value, matches the requirement ID pattern. An object with Text but no requirement ID SHALL be a `new-object`; an object with neither SHALL be reported as `skipped`. A second object with the same requirement ID SHALL be reported as `duplicate-object` and ignored. A register column SHALL be compared only when the file defines an attribute for it; columns the file does not define are left untouched.

#### Scenario: Vendor file with standard names
- **WHEN** a vendor file identifies object `_poly-1` by `ReqIF.ForeignID` = `R-001`, carries `ReqIF.Text` as XHTML equal to the register text, an enumeration `priority` = `should`, and an unknown attribute `Vendor comment`
- **THEN** the diff reports `R-001` as `changed-attribute` on `Priority` with `should`, plus `xhtml-flattened` and `unmapped-attribute` entries, lists `Vendor comment` under `unmapped`, and reports a heading-only object as `skipped`

### Requirement: Import diff classes and output
Import SHALL print the diff whether or not `--diff` is given (the flag is accepted and has no further effect). Each finding SHALL have one class: `changed-text` (Text differs), `changed-attribute` (another compared column differs), `invalid-value` (the new value of a column that has an enum in `schema.attributes.enums` is not one of its values, ignoring case; empty and `TBD` are always valid), `new-object`, `missing-object`, `unmapped-attribute`, `xhtml-flattened`, plus read-only `duplicate-object`, `skipped` and `not exported`. Values SHALL be compared after whitespace normalization. A requirement is `missing-object` when it is in the newest `<workspace>/exports/*.reqif` that shares a `SPECIFICATION` identifier with the file but is absent from the file; register rows absent from that export are `not exported`. When no export matches, every register row absent from the file is `missing-object`. `--format md` (default) SHALL print `# ReqIF import diff: <file>` with `## Summary` (class counts, including `unchanged`), `## Changes to decide`, `## Read only (not imported)` and `## Next` sections; `--format json` SHALL print an object with `source`, `header`, `compared_with`, `changes`, `readonly`, `counts`, `defined` and `unmapped`. The recommendation for a `new-object` without an ID SHALL name the next free requirement ID, which is one above the highest requirement number found in the register and in any `.csv`, `.md`, `.json`, `.txt`, `.yaml` or `.yml` file under the workspace, so withdrawn IDs are never reused.

#### Scenario: Round trip has no changes
- **WHEN** an unchanged default export is imported with `--format json`
- **THEN** `changes` is empty, `counts.unchanged` is 3, the only read-only entry is withdrawn `R-004` as `not exported`, and the exit code is 0

#### Scenario: Vendor edits, drops and additions
- **WHEN** the vendor changes `R-001`'s Title, drops `R-003`, and adds an object `R-050` and an object `_vendor-7` with Text but no ID
- **THEN** the changes are `changed-attribute R-001`, `new-object R-050`, `new-object _vendor-7` and `missing-object R-003`, `counts.unchanged` is 1, and the Markdown recommendation says `If accepted: new row R-005`

#### Scenario: Enum checking
- **WHEN** the vendor sets `R-001` Status to `Accepted` and Type to `TBD`
- **THEN** Status is classed `invalid-value` and Type is classed `changed-attribute`

### Requirement: Applying an import
With `--apply`, after printing the diff, the system SHALL write `changed-text` and `changed-attribute` cells and `new-object` rows into `<workspace>/requirements.csv`, normalizing enum values to the schema's spelling. A `new-object` row SHALL keep the object's requirement ID or take the next free ID, and SHALL get `Status=draft`, `Source=reqif:<file name>#<IDENTIFIER>`, and `TBD` in any empty schema-required column. The system SHALL never delete a row and SHALL never write `missing-object`. It SHALL print `wrote <file>: <n> cell change(s), <m> row(s) added, no row deleted` followed by every written change and every held-back item; when nothing is written it SHALL print `nothing to apply` and leave the file unchanged. With `--format json` the apply log follows the JSON on stdout.

#### Scenario: Apply writes but never deletes
- **WHEN** the vendor file from the edits/drops/additions scenario is applied
- **THEN** stdout contains `1 cell change(s), 2 row(s) added, no row deleted`, the IDs are `R-001, R-002, R-003, R-004, R-050, R-005`, `R-003` is still present, and `R-005` has `Status=draft`, `Source=reqif:vendor.reqif#_vendor-7` and `Rationale=TBD`

#### Scenario: Nothing to apply
- **WHEN** an unchanged export is imported with `--apply`
- **THEN** stdout contains `nothing to apply` and `requirements.csv` is byte-identical

### Requirement: Invalid values and --allow-invalid
During `--apply`, the system SHALL hold back each `invalid-value` change on an existing row and print `held back: <ID> <column>=<value> (invalid-value; --allow-invalid overrides)`, unless `--allow-invalid` is given, in which case the value SHALL be written as received. For a `new-object`, a cell with an invalid enum value SHALL always be written empty (then `TBD` if the column is required) and reported as held back; `--allow-invalid` does not change this in the code, although the help text does not say so.

#### Scenario: Held back by default
- **WHEN** a vendor file sets `R-001` Status to `Accepted` and is applied without `--allow-invalid`
- **THEN** stdout contains `held back: R-001 Status='Accepted'` and the register Status stays `agreed`

#### Scenario: Forced with --allow-invalid
- **WHEN** the same file is applied with `--allow-invalid`
- **THEN** the register Status becomes `Accepted`

### Requirement: Version bump and lifecycle on text change
When `--apply` writes a Text change and the register has a `Version` column, the system SHALL increment `Version` (an empty value counts as 1) on any status; a non-integer Version SHALL be held back for a manual increment. When the row's previous Status was `agreed`, `implemented` or `verified`, the system SHALL set `Status=proposed`, unless `--cr CR-nnn` is given, in which case it SHALL set `Status=agreed` and append the CR ID to `Links` when that column exists and does not already hold it. Changes to columns other than Text SHALL NOT change Status or Version. `--cr` SHALL be checked against the schema's change-request ID pattern (exit 2 when it does not match); the system does not check that the change request exists or is approved.

#### Scenario: Text change without a change request
- **WHEN** Text changes on `R-001` (agreed, empty Version), `R-002` (implemented, Version 3) and `R-003` (draft, Version 1) and the file is applied
- **THEN** `R-001` becomes `proposed` with Version 2, `R-002` becomes `proposed` with Version 4, and `R-003` stays `draft` with Version 2

#### Scenario: Text change approved by a change request
- **WHEN** Text changes on `R-001` (agreed, Links `RDR-001`) and `R-002` (verified, empty Links) and the file is applied with `--cr CR-014`
- **THEN** `R-001` stays `agreed` with Links `RDR-001 CR-014`, and `R-002` goes back to `agreed` with Links `CR-014`

#### Scenario: Malformed change request ID
- **WHEN** `--cr nope` is given
- **THEN** the exit code is 2

#### Scenario: Attribute change keeps status
- **WHEN** only the Title of agreed `R-001` changes and the file is applied
- **THEN** `R-001` keeps `Status=agreed`

### Requirement: Adding columns
With `--add-columns`, every attribute in the file that maps to no register column and is not a `ReqIF.ForeignID`, `ReqIF.Text` or `ReqIF.Name` standard name SHALL be appended as a new register column, so its values are compared and, with `--apply`, written. The help text says this option works with `--apply`; the code also applies it without `--apply`, where it changes only the diff (the attribute is compared instead of reported as `unmapped-attribute`) and writes nothing.

#### Scenario: Vendor attribute becomes a column
- **WHEN** a vendor file with attribute `Vendor comment` = `Please confirm` on `R-001` is imported with `--apply --add-columns`
- **THEN** `Vendor comment` is the last column of `requirements.csv`, `R-001` holds `Please confirm`, columns the file does not define (Title) are untouched, and no row is added or removed

### Requirement: Exit codes
The system SHALL exit with code 2 on usage, parse, value or file errors, printing `error: <message>` on stderr. `export` SHALL exit with 0 on success. `import` without `--apply` SHALL exit with 1 when any finding other than `not exported` or `skipped` exists (including `unmapped-attribute`, `xhtml-flattened` and `duplicate-object`), and with 0 otherwise. `import --apply` SHALL exit with 0 when it wrote the register, even if `missing-object` or held-back items remain; when nothing was written it SHALL exit with 1 if any item was held back and with 0 otherwise. The tooling contract's "Exit 1 when differences exist" therefore holds only without `--apply`.

#### Scenario: Differences found
- **WHEN** a vendor file that differs from the register is imported without `--apply`
- **THEN** the exit code is 1

#### Scenario: Applied with held-back values
- **WHEN** a file with one valid attribute change and one invalid enum value is applied
- **THEN** the valid change is written, the invalid one is held back, and the exit code is 0

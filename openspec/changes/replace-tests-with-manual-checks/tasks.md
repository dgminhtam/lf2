## 1. Project Instructions

- [x] 1.1 Rewrite the `AGENTS.md` verification section as `Manual Checks`.
- [x] 1.2 Remove instructions that require `py -m unittest discover -s tests`.
- [x] 1.3 Remove instructions that require full decrypt, encrypt, `verify`, or `validate-manifest` workflows by default.
- [x] 1.4 Add guidance that command-based checks only run when the user explicitly requests a specific command.

## 2. OpenSpec Task Wording

- [x] 2.1 Update active OpenSpec task lists that ask agents to add unit tests, create test fixtures, or run unit tests.
- [x] 2.2 Replace `Tests And Verification` sections with `Manual Checks` or `Manual Acceptance` sections.
- [x] 2.3 Reword full verification or validation workflow tasks as targeted manual inspection tasks.
- [x] 2.4 Keep optional tool commands documented only as user-directed utilities.

## 3. Manual Check Guidance

- [x] 3.1 Add manual check examples for sprite/image changes: dimensions, background color-key cleanliness, visual comparison, and game preview.
- [x] 3.2 Add manual check examples for DAT/data changes: targeted text inspection, relevant file existence, changed reference review, and game behavior check.
- [x] 3.3 Add manual check examples for instruction/spec changes: text search for remaining unwanted test language and review the matching lines manually.

## 4. Final Review

- [x] 4.1 Search project guidance and active OpenSpec artifacts for remaining required automated test wording.
- [x] 4.2 Confirm any remaining `test`, `verify`, or `validate` wording is optional, descriptive, or part of existing tool names rather than a required agent step.
- [x] 4.3 Report the changed instruction files and manual-check policy summary without running automated tests.

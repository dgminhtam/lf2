## Why

This LF2 workspace is an asset and data editing project where automated tests and full verification commands slow down iteration without answering the most important question: whether the edited asset or DAT behaves correctly in the game. The project should guide agents toward manual checks and targeted inspection instead of running test suites or broad verify workflows by default.

## What Changes

- Replace project instructions that tell agents to run unit tests, bulk decrypt/encrypt, or full verify commands after changes.
- Change verification language to manual checks focused on the edited asset, DAT file, manifest entry, or game behavior.
- Update OpenSpec task language that asks for tests or automated verification so it instead asks for manual check notes.
- Preserve tool commands such as `verify` and `validate-manifest` as available manual utilities, but stop presenting them as required agent steps.
- **BREAKING**: Agents will no longer be expected to run automated tests anywhere in this project unless the user explicitly asks for a specific command.

## Capabilities

### New Capabilities
- `manual-check-verification`: Defines the project-wide expectation that changes are checked manually or by targeted inspection, not by automatic test suites.

### Modified Capabilities

## Impact

- Affected guidance: `AGENTS.md`.
- Affected OpenSpec change artifacts: task lists and wording in active changes that currently request unit tests, test fixtures, full verification workflows, or validation sections.
- Affected agent behavior: future work should avoid running `py -m unittest discover -s tests`, full decrypt/encrypt/verify loops, or broad validation workflows unless explicitly requested by the user.
- No runtime code, LF2 assets, DAT codec behavior, or game output behavior changes are included in this proposal.

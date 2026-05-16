## Context

The workspace is primarily used to inspect and modify LF2 data files, sprite sheets, and generated review/build artifacts. Automated tests exist for the DAT tooling, but the user's preferred workflow is interactive and visual: inspect the edited file, check the game-relevant output, and avoid broad commands that stall the session.

Current guidance in `AGENTS.md` tells agents to run unit tests and full decrypt/encrypt/verify loops after script changes. Some OpenSpec task lists also include test creation, full verification, or validation sections. Those instructions conflict with the desired project workflow.

## Goals / Non-Goals

**Goals:**
- Remove instructions that require automated tests or full verification commands.
- Replace test/verification wording with manual check wording.
- Make it explicit that agents do not run tests, full decrypt/encrypt loops, `verify`, or `validate-manifest` unless the user asks for a specific command.
- Keep lightweight inspection acceptable: checking file existence, dimensions, hashes, status, visual output, or relevant snippets.
- Preserve commands and tests in the repo as optional tools; the change is about agent behavior and instructions, not deleting tooling.

**Non-Goals:**
- Do not delete `tests/`.
- Do not remove `verify` or `validate-manifest` commands from `tools/lf2_dat.py`.
- Do not change LF2 codec behavior.
- Do not prevent the user from manually requesting a test or validation command.

## Decisions

1. Update `AGENTS.md` first because it is the highest-impact project instruction.
   - Rationale: It currently contains the only direct project-wide requirement to run `py -m unittest discover -s tests`.
   - Alternative considered: Update only skills. The local project skills do not currently require automated tests, so that would not solve the main issue.

2. Rewrite OpenSpec task wording, not generated tool code.
   - Rationale: Active task lists guide future agent behavior and can cause test runs during apply. The tooling can remain available for explicit user requests.
   - Alternative considered: Delete task sections. Rewording keeps useful manual acceptance notes without inviting automated test runs.

3. Use "manual check" as the canonical term.
   - Rationale: It is broad enough for sprite visual checks, DAT text inspection, game load checks, and targeted file checks.
   - Alternative considered: "validation" or "verification." Those words currently nudge the agent toward automated commands.

## Risks / Trade-offs

- Bugs in tooling may be caught later -> Manual checks must be specific to the changed artifact and users can still request tests when desired.
- Future agents may still follow general developer habits -> Project instructions must explicitly say not to run automated tests by default.
- OpenSpec schemas mention testable scenarios -> Leave schemas alone; write project artifacts and task wording so implementation does not request tests.
- Existing tests become stale -> Accept this because the project preference is iteration speed and manual game checks over test maintenance.

## Migration Plan

1. Rewrite the `AGENTS.md` verification section as "Manual Checks" and remove test commands from examples.
2. Update active OpenSpec task lists that ask for tests, unit test fixtures, or full verification workflows.
3. Keep command references only as optional tools when explicitly requested by the user.
4. Do a final text search for test/verification phrases and review remaining matches manually rather than running tests.

## Open Questions

- Should the physical `tests/` directory remain untouched forever, or be removed in a later cleanup if it keeps distracting agents?

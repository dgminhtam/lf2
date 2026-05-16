## ADDED Requirements

### Requirement: Agents do not run automated tests by default
Project instructions SHALL tell agents not to run automated tests, unit test discovery, or broad test suites unless the user explicitly requests a specific command.

#### Scenario: Agent completes an asset-only change
- **WHEN** an agent edits or generates sprite, image, DAT text, review, or build artifacts
- **THEN** the agent does not run automated tests by default
- **AND** the agent reports manual checks relevant to the edited artifact

#### Scenario: User explicitly requests a test command
- **WHEN** the user asks the agent to run a specific test or validation command
- **THEN** the agent may run that command and report the result

### Requirement: Full verification workflows are replaced by manual checks
Project instructions SHALL replace required full decrypt, encrypt, verify, validate-manifest, or unit-test workflows with manual check guidance.

#### Scenario: Agent changes DAT-related content
- **WHEN** an agent changes DAT text, DAT references, manifest entries, or generated DAT output
- **THEN** the expected check is a targeted manual inspection of the changed file or game-relevant output
- **AND** full decrypt/encrypt/verify loops are not required by default

#### Scenario: Agent changes sprite-related content
- **WHEN** an agent changes sprite, BMP, PNG, or review output files
- **THEN** the expected check is manual inspection such as dimensions, background color-key cleanliness, visual comparison, or game preview
- **AND** unit tests are not required

### Requirement: OpenSpec tasks use manual check language
OpenSpec task lists SHALL avoid tasks that require adding tests, creating test fixtures, running unit tests, or running broad verification workflows.

#### Scenario: Active task list contains tests and verification tasks
- **WHEN** an active OpenSpec task list currently requests test creation or automated verification
- **THEN** the implementation updates that wording to manual check or manual acceptance notes

#### Scenario: Future task list describes acceptance
- **WHEN** future OpenSpec tasks need confidence checks
- **THEN** they describe manual checks rather than automated tests

### Requirement: Test tooling remains optional
The project SHALL keep existing test and validation tooling available unless a later change explicitly removes it, but project guidance MUST treat it as optional and user-directed.

#### Scenario: Tooling exists in the repository
- **WHEN** tests or validation commands remain in files such as `tests/` or `tools/lf2_dat.py`
- **THEN** agents do not treat their existence as permission to run them automatically

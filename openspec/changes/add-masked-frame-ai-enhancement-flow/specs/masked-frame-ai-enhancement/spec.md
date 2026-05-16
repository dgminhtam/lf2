## ADDED Requirements

### Requirement: Sheet is split into fixed cells
The skill SHALL provide an optional AI enhancement lane that splits LF2 sprite sheets into fixed cells before AI processing.

#### Scenario: LF2 sheet metadata is available
- **WHEN** a sheet has DAT metadata with `w`, `h`, `row`, `col`, and frame range
- **THEN** the workflow SHALL derive exact per-cell canvas bounds from that metadata

#### Scenario: Cells are extracted
- **WHEN** the masked AI lane is prepared
- **THEN** each extracted cell SHALL preserve the exact source cell width and height

### Requirement: Per-cell masks constrain AI changes
The workflow SHALL create a per-cell mask from the existing subject silhouette and restrict AI enhancement to that mask.

#### Scenario: Cell mask is generated
- **WHEN** a source cell is prepared for AI
- **THEN** the workflow SHALL generate a mask from the existing alpha or LF2 color-key silhouette

#### Scenario: AI prompt is prepared
- **WHEN** a masked cell is sent for AI enhancement
- **THEN** the prompt SHALL require the exact cell canvas, pose, silhouette, proportions, character identity, and existing effects to be preserved

#### Scenario: AI output is constrained
- **WHEN** AI returns an enhanced cell
- **THEN** pixels outside the allowed mask expansion SHALL be treated as unsafe changes

### Requirement: Generated cells are compared before acceptance
The workflow SHALL compare each generated cell against its source before accepting it for sheet reconstruction.

#### Scenario: Canvas size changes
- **WHEN** a generated cell does not match the source cell dimensions
- **THEN** the cell SHALL be rejected

#### Scenario: Silhouette changes too much
- **WHEN** generated alpha or subject area changes beyond configured thresholds
- **THEN** the cell SHALL be rejected or queued for retry

#### Scenario: Bounding box drifts
- **WHEN** the generated subject bounding box shifts beyond configured pixel thresholds
- **THEN** the cell SHALL be rejected or queued for retry

#### Scenario: Out-of-mask pixels appear
- **WHEN** generated pixels appear outside the allowed mask expansion
- **THEN** the cell SHALL be rejected or cleaned before it can be accepted

### Requirement: Rebuild uses only accepted cells
The workflow SHALL rebuild a full sprite sheet only from accepted generated cells and safe fallbacks.

#### Scenario: Cell is accepted
- **WHEN** a generated cell passes comparison checks
- **THEN** it MAY replace the corresponding source cell in the rebuilt sheet

#### Scenario: Cell is rejected
- **WHEN** a generated cell fails comparison checks
- **THEN** the rebuilt sheet SHALL use the original source cell or a retried accepted cell

#### Scenario: Sheet is rebuilt
- **WHEN** all target cells are accepted or safely resolved
- **THEN** the rebuilt sheet SHALL preserve the original sheet dimensions and cell positions

### Requirement: Runtime export remains LF2-safe
The masked AI lane SHALL continue through the existing LF2 runtime export and validation flow after sheet reconstruction.

#### Scenario: Rebuilt sheet is ready
- **WHEN** a rebuilt sheet is selected for runtime use
- **THEN** the workflow SHALL export LF2-compatible BMP output and matching mirror BMP using the existing runtime export path

#### Scenario: Runtime output is validated
- **WHEN** runtime BMP files are produced
- **THEN** the workflow SHALL validate dimensions, format, mirror presence, and DAT path expectations before build handoff

### Requirement: Masked AI is optional
The skill SHALL document masked per-frame AI enhancement as an optional advanced lane, not the default enhancement path.

#### Scenario: User asks for normal enhancement
- **WHEN** the user asks for sprite cleanup without explicitly requesting AI detail work
- **THEN** the workflow SHALL prefer deterministic cleanup and enhancement

#### Scenario: User asks for cautious AI detail enhancement
- **WHEN** the user asks for AI detail enhancement with safety constraints
- **THEN** the workflow SHALL use the masked per-cell AI lane

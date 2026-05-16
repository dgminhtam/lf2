## ADDED Requirements

### Requirement: Original-size AI enhancement is the default
The skill SHALL default to enhancing full LF2 sprite sheets at the original sheet size while preserving the original grid, frame order, frame positions, and DAT `w`/`h` values.

#### Scenario: Source sheet uses normal LF2 size
- **WHEN** the user asks to enhance an LF2 sprite sheet without requesting an oversized experiment
- **THEN** the skill SHALL preserve the original sheet dimensions and DAT `w`/`h` values for the runtime output

#### Scenario: AI output has a different canvas size
- **WHEN** the AI-generated source/review image does not match the original sheet dimensions
- **THEN** the workflow SHALL normalize the output back to the original sheet dimensions before BMP export

### Requirement: AI enhancement remains the quality step
The skill SHALL use AI enhancement to improve the full sheet while preserving character identity, poses, silhouettes, frame layout, and LF2 sprite style.

#### Scenario: Full-sheet prompt is prepared
- **WHEN** an LF2 sheet is sent for AI enhancement
- **THEN** the prompt SHALL require the exact sheet canvas, grid layout, frame order, poses, silhouettes, proportions, character identity, and black background to be preserved

#### Scenario: Output violates frame layout
- **WHEN** the AI output drops frames, reorders frames, crops the sheet, or shifts the grid substantially
- **THEN** the output SHALL be rejected or regenerated before runtime export

### Requirement: PNG is source/review and BMP is runtime
The skill SHALL treat PNG outputs as source/review/intermediate files and use BMP files for LF2 runtime DAT references.

#### Scenario: Runtime asset is produced
- **WHEN** an enhanced LF2 sprite sheet is prepared for in-game use
- **THEN** the final referenced asset SHALL be a `.bmp` file, not a `.png` file

#### Scenario: 24-bit BMP is exported
- **WHEN** the runtime BMP is generated
- **THEN** the workflow SHALL create a `Format24bppRgb` BMP first unless the user explicitly requests an indexed fallback

### Requirement: Color-key background is cleaned
The skill SHALL clean LF2 sprite backgrounds so runtime BMP files use pure `RGB(0,0,0)` for transparent areas.

#### Scenario: Near-black contamination exists
- **WHEN** the source or AI output contains near-black background pixels
- **THEN** the workflow SHALL clean or isolate those pixels and flatten runtime output onto pure `RGB(0,0,0)`

#### Scenario: Dark sprite details are present
- **WHEN** dark character details are near the background threshold
- **THEN** the workflow SHALL use conservative thresholding and report cleanup settings so the result can be visually reviewed

### Requirement: Mirror BMP is generated
The skill SHALL create or update a matching `_mirror.bmp` for every LF2 runtime BMP sheet it changes.

#### Scenario: Runtime BMP is created
- **WHEN** a final runtime BMP sheet is exported
- **THEN** a matching `_mirror.bmp` SHALL be created with the same dimensions and compatible BMP format

### Requirement: Helper scripts support the standard flow
The skill SHALL include reusable scripts that perform the repeatable inspection, preparation, normalization, cleanup, export, mirror, and validation steps.

#### Scenario: Sheet is inspected
- **WHEN** the workflow starts
- **THEN** a helper script SHALL be available to report image size, BMP format, DAT metadata, and color-key statistics

#### Scenario: AI output is normalized
- **WHEN** the AI source/review output is selected
- **THEN** a helper script SHALL be available to normalize it to the target LF2 sheet dimensions

#### Scenario: Runtime output is validated
- **WHEN** a runtime BMP and mirror are created
- **THEN** a helper script SHALL be available to validate dimensions, BMP format, mirror presence, DAT path expectations, and black-background cleanliness

### Requirement: Supersampling is optional
The skill SHALL keep 2x/supersampling as an optional branch for stronger AI enhancement, not the default LF2 runtime flow.

#### Scenario: User requests stronger AI redraw
- **WHEN** the user asks for a stronger HD redraw or accepts a supersampling pass
- **THEN** the workflow MAY use a 2x source/review image but SHALL downsample back to the original sheet size before normal runtime BMP export

#### Scenario: User requests oversized experiment
- **WHEN** the user explicitly asks to test an oversized character
- **THEN** the workflow MAY increase sheet dimensions and DAT `w`/`h`, while documenting that this changes in-game scale and may require point/hitbox retuning

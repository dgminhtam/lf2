## ADDED Requirements

### Requirement: Review outputs are staged outside source and build trees
The workflow SHALL write Louis HD review artifacts under `review/louis-hd/` and MUST NOT modify files under `origin/` or replace playable assets under `build/`.

#### Scenario: Review folder is generated
- **WHEN** the Louis HD review workflow runs
- **THEN** it creates or updates review artifacts under `review/louis-hd/`
- **AND** files under `origin/` remain unchanged
- **AND** files under `build/sprite/sys/` are not replaced by review outputs

### Requirement: Full Louis asset scope is included
The workflow SHALL include Louis, LouisEX, and Louis armor sprite assets referenced by their LF2 data files in the review scope.

#### Scenario: Non-mirror source sheets are selected
- **WHEN** the workflow builds the source manifest
- **THEN** it includes `louis_0.bmp`, `louis_1.bmp`, `louis_2.bmp`, `louis_f.bmp`, `louis_s.bmp`, `louisEX_0.bmp`, `louisEX_1.bmp`, `louisEX_2.bmp`, `louisEX_3.bmp`, `louisEX_4.bmp`, `louisEX_f.bmp`, `louisEX_s.bmp`, `weapon10.bmp`, and `weapon11.bmp`

#### Scenario: Mirror source sheets are represented by derivation
- **WHEN** the workflow records mirror assets
- **THEN** it marks Louis, LouisEX, and armor mirror BMPs as derived from their corresponding non-mirror outputs by horizontal flip

### Requirement: Whole-sheet previews are created for review
The workflow SHALL create whole-sheet preview images while preserving the source sheet layout, frame order, black background, and dimensions metadata.

#### Scenario: Source preview is created
- **WHEN** a source BMP is prepared for enhancement
- **THEN** a whole-sheet PNG preview is written under `review/louis-hd/source-preview/`
- **AND** the preview keeps the complete source sheet rather than a cropped sample strip

#### Scenario: AI preview is staged
- **WHEN** an AI-enhanced output is accepted as a review candidate
- **THEN** it is written under `review/louis-hd/ai-preview/`
- **AND** it remains classified as a preview asset pending user approval

### Requirement: Mirror previews are generated mechanically
The workflow SHALL generate mirror review outputs by horizontally flipping approved non-mirror AI previews instead of asking AI to redraw mirror sheets independently.

#### Scenario: Mirror preview is derived
- **WHEN** a non-mirror AI preview has a matching LF2 mirror asset
- **THEN** the workflow writes the derived mirror output under `review/louis-hd/mirror-preview/`
- **AND** the manifest records the non-mirror source used for the flip

### Requirement: Review manifest records manual check metadata
The workflow SHALL write a manifest describing the staged source, preview, AI, and mirror outputs needed for user review and later integration.

#### Scenario: Manifest records each asset
- **WHEN** review artifacts are generated
- **THEN** `review/louis-hd/manifest.json` contains each source path, source dimensions, source checksum, frame metadata when available, preview output path, AI output path when present, and mirror derivation when applicable

#### Scenario: Manifest supports approval gating
- **WHEN** review outputs are staged
- **THEN** the manifest identifies outputs as pending review rather than game-ready replacements

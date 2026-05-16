## ADDED Requirements

### Requirement: Non-AI ARGB enhancement is the default
The skill SHALL default to deterministic non-AI enhancement for LF2 sprite sheets using 32bpp ARGB working and runtime output.

#### Scenario: User asks for normal sprite enhancement
- **WHEN** the user asks to improve an LF2 sprite sheet without explicitly requesting AI
- **THEN** the workflow SHALL use non-AI processing by default

#### Scenario: Runtime output is produced
- **WHEN** the enhanced sheet is prepared for LF2 runtime
- **THEN** the workflow SHALL export a 32bpp ARGB BMP and matching `_mirror.bmp`

### Requirement: Original LF2 dimensions and metadata are preserved
The workflow SHALL preserve source sheet dimensions, cell layout, and DAT `w`/`h` unless the user explicitly requests a size experiment.

#### Scenario: Normal enhancement is performed
- **WHEN** a source sheet is enhanced
- **THEN** the output sheet SHALL keep the original width, height, row, col, and DAT `w`/`h`

#### Scenario: Optional upscale/downsample is used
- **WHEN** a tiny deterministic upscale/downsample pass is used for quality
- **THEN** the final runtime output SHALL return to the original sheet dimensions

### Requirement: Background becomes alpha via connected masking
The workflow SHALL convert black/near-black background into alpha transparency using a background-connected mask.

#### Scenario: Background mask is extracted
- **WHEN** the workflow processes a source LF2 sheet
- **THEN** it SHALL flood-fill from sheet or cell edges to identify background-connected black/near-black pixels

#### Scenario: Dark subject details exist
- **WHEN** dark hair, boots, pants, shadows, or effects are not connected to the background
- **THEN** those subject pixels SHALL remain visible and SHALL NOT be removed only because they are dark

### Requirement: Edge cleanup removes black matte halos
The workflow SHALL clean and decontaminate edges after alpha extraction.

#### Scenario: Edge pixels are contaminated by black matte
- **WHEN** visible sprite edge pixels are darkened by the original black background
- **THEN** the workflow SHALL adjust those edge pixels without expanding the silhouette unexpectedly

#### Scenario: Alpha is preserved
- **WHEN** edge cleanup completes
- **THEN** transparent background pixels SHALL remain transparent in the ARGB working image

### Requirement: Enhancement filters are mild and subject-only
The workflow SHALL apply sharpening, local contrast, and color cleanup mildly and only to visible sprite pixels.

#### Scenario: Sharpening is applied
- **WHEN** the workflow sharpens the sheet
- **THEN** it SHALL avoid sharpening fully transparent background pixels

#### Scenario: Color cleanup is applied
- **WHEN** the workflow adjusts color or contrast
- **THEN** it SHALL preserve pose, silhouette, frame layout, and character identity

### Requirement: Mirror generation preserves alpha
The workflow SHALL create a matching mirror BMP that preserves dimensions, 32bpp ARGB format, and alpha transparency.

#### Scenario: Mirror is created
- **WHEN** a runtime ARGB BMP is exported
- **THEN** a matching `_mirror.bmp` SHALL be generated with the same dimensions and alpha behavior

### Requirement: Validation supports ARGB output
The workflow SHALL validate ARGB runtime sheets and report compatibility-relevant metadata.

#### Scenario: ARGB runtime sheet is validated
- **WHEN** validation runs on a runtime BMP
- **THEN** it SHALL report dimensions, bit depth, alpha presence, mirror presence, DAT path expectations, and any opaque background leftovers

#### Scenario: ARGB output fails in-game
- **WHEN** the user reports that ARGB BMP output fails in LF2
- **THEN** the workflow SHALL support a fallback export to pure-black BMP output

### Requirement: AI is optional and advanced
The skill SHALL demote AI enhancement to an optional advanced path.

#### Scenario: User requests AI explicitly
- **WHEN** the user explicitly asks to use AI enhancement
- **THEN** the skill MAY use an AI lane with clear warnings about frame/layout risk

#### Scenario: User does not request AI
- **WHEN** the user does not request AI
- **THEN** the workflow SHALL avoid AI redraw

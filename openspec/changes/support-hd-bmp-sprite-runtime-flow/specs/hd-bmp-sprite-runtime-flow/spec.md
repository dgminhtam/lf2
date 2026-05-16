## ADDED Requirements

### Requirement: HD PNG remains source and BMP becomes runtime asset
The workflow SHALL treat AI-generated HD PNG sprite sheets as source/review assets and use BMP files for LF2 runtime DAT references.

#### Scenario: HD PNG is converted for runtime
- **WHEN** a WoodyEX HD PNG sheet is selected for LF2 testing
- **THEN** the workflow SHALL create a same-size BMP runtime sheet in the WoodyEX editable asset folder

#### Scenario: DAT references BMP instead of PNG
- **WHEN** the HD runtime test is applied to WoodyEX frames `0-69`
- **THEN** `decrypted/data/woodyEX.dat.txt` SHALL reference a `.bmp` sheet path with `w: 158 h: 158 row: 10 col: 7`

### Requirement: Mirror BMP is produced for changed sheets
The workflow SHALL produce a matching mirror BMP for every HD BMP sheet used by WoodyEX runtime testing.

#### Scenario: Mirror asset exists for HD BMP
- **WHEN** the HD BMP sheet is created
- **THEN** a corresponding `_mirror.bmp` file SHALL exist beside it in the WoodyEX editable asset folder

#### Scenario: Mirror asset is copied to build
- **WHEN** the HD BMP runtime build is prepared
- **THEN** the matching `_mirror.bmp` file SHALL exist in `build/sprite/sys/woodyEX/`

### Requirement: Runtime compatibility result is captured
The workflow SHALL capture whether the generated BMP format works in LF2 so future HD sprite work can use the right conversion target.

#### Scenario: 24-bit BMP works
- **WHEN** LF2 renders the HD BMP sheet from `build/`
- **THEN** the result SHALL be recorded as 24-bit BMP supported for this HD sprite flow

#### Scenario: 24-bit BMP fails
- **WHEN** LF2 does not render the HD BMP sheet or crashes while loading it
- **THEN** the next fallback SHALL be an 8-bit indexed BMP conversion from the same PNG source

### Requirement: Rollback remains available
The workflow SHALL keep the original WoodyEX BMP sheet reference recoverable.

#### Scenario: HD BMP test is reverted
- **WHEN** the test is complete or fails
- **THEN** WoodyEX frame `0-69` SHALL be restorable to `sprite\sys\woodyEX\woodyEX_0.bmp` with `w: 79 h: 79 row: 10 col: 7`

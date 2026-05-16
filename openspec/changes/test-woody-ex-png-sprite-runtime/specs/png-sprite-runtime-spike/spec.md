## ADDED Requirements

### Requirement: PNG sprite runtime spike
The change SHALL provide a reversible runtime spike that references the WoodyEX HD PNG sheet directly from LF2 DAT data.

#### Scenario: PNG sheet is referenced for WoodyEX frames 0-69
- **WHEN** the spike is applied
- **THEN** `decrypted/data/woodyEX.dat.txt` SHALL reference `sprite\sys\woodyEX\woodyEX_0_hd_sheet_ai_1600x1120.png` for `file(0-69)` with `w: 158 h: 158 row: 10 col: 7`

#### Scenario: PNG file is available in build output
- **WHEN** the spike build is prepared
- **THEN** `build/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png` SHALL exist so LF2 can attempt to load the referenced PNG

#### Scenario: Original BMP path remains recoverable
- **WHEN** the PNG runtime test is complete or fails
- **THEN** the WoodyEX frame `0-69` reference SHALL be restorable to `sprite\sys\woodyEX\woodyEX_0.bmp` with `w: 79 h: 79 row: 10 col: 7`

### Requirement: Manual runtime result capture
The change SHALL capture the manual LF2 runtime result as a short note so future sprite format decisions can rely on observed behavior.

#### Scenario: Runtime result is recorded
- **WHEN** LF2 is opened from `build/` after the spike build
- **THEN** the observed result SHALL be recorded as PNG supported, PNG unsupported, or inconclusive with a short reason

## ADDED Requirements

### Requirement: Prepare Selected Editable Assets
The workflow SHALL copy explicitly selected LF2 asset files from `origin/` into matching paths under `decrypted/` without modifying `origin/`.

#### Scenario: Copy selected sprite asset
- **WHEN** the user prepares `sprite/sys/woody_0.bmp` as an editable asset
- **THEN** `decrypted/sprite/sys/woody_0.bmp` exists with the same bytes as `origin/sprite/sys/woody_0.bmp`
- **AND** `origin/sprite/sys/woody_0.bmp` is not modified

#### Scenario: Existing editable asset is preserved
- **WHEN** `decrypted/sprite/sys/woody_0.bmp` already exists
- **AND** the user prepares `sprite/sys/woody_0.bmp` without an explicit overwrite option
- **THEN** the workflow leaves `decrypted/sprite/sys/woody_0.bmp` unchanged
- **AND** the result reports the asset as skipped

#### Scenario: Missing original asset is reported
- **WHEN** the user prepares `sprite/sys/missing.bmp` as an editable asset
- **AND** `origin/sprite/sys/missing.bmp` does not exist
- **THEN** the workflow reports `sprite/sys/missing.bmp` as missing

### Requirement: Build Copies Asset Overlays
The workflow SHALL copy supported asset files from `decrypted/` into matching paths under `build/` during the mod build workflow.

#### Scenario: Copy edited sprite to build
- **WHEN** `decrypted/sprite/sys/woodyEX_0.bmp` exists
- **AND** the user builds the mod output
- **THEN** `build/sprite/sys/woodyEX_0.bmp` exists with the same bytes as `decrypted/sprite/sys/woodyEX_0.bmp`

#### Scenario: Dat build still encrypts dat files
- **WHEN** `decrypted/data/woodyEX.dat.txt` exists
- **AND** `decrypted/sprite/sys/woodyEX_0.bmp` exists
- **AND** the user builds the mod output
- **THEN** the workflow writes encrypted dat output to `build/data/woodyEX.dat`
- **AND** the workflow copies sprite output to `build/sprite/sys/woodyEX_0.bmp`

### Requirement: Asset Overlay Scope Is Restricted
The workflow SHALL only treat supported LF2 asset extensions as buildable asset overlays and MUST NOT copy arbitrary working files from `decrypted/` into `build/`.

#### Scenario: Supported BMP asset is copied
- **WHEN** `decrypted/sprite/sys/woodyEX_f.bmp` exists
- **AND** the user builds the mod output
- **THEN** the workflow copies it to `build/sprite/sys/woodyEX_f.bmp`

#### Scenario: Metadata file is not copied as an asset
- **WHEN** `decrypted/.lf2_dat_metadata.json` exists
- **AND** the user builds the mod output
- **THEN** the workflow does not copy it to `build/.lf2_dat_metadata.json` as an asset overlay

### Requirement: Asset References Resolve Through Editable Overlay
The workflow SHALL resolve asset references in readable `.dat.txt` files by checking `decrypted/` first and `origin/` second.

#### Scenario: Editable sprite reference is resolved
- **WHEN** `decrypted/data/woodyEX.dat.txt` references `sprite\sys\woodyEX_0.bmp`
- **AND** `decrypted/sprite/sys/woodyEX_0.bmp` exists
- **THEN** manual asset checks report the reference as resolved from `decrypted/`

#### Scenario: Shared original sprite reference is resolved
- **WHEN** `decrypted/data/woodyEX.dat.txt` references `sprite\sys\woody_0.bmp`
- **AND** `decrypted/sprite/sys/woody_0.bmp` does not exist
- **AND** `origin/sprite/sys/woody_0.bmp` exists
- **THEN** manual asset checks report the reference as resolved from `origin/`

#### Scenario: Missing sprite reference is reported
- **WHEN** `decrypted/data/woodyEX.dat.txt` references `sprite\sys\missing.bmp`
- **AND** the file does not exist under `decrypted/` or `origin/`
- **THEN** manual asset checks report `sprite/sys/missing.bmp` as missing

### Requirement: Build Asset Availability Is Reported
The workflow SHALL report whether asset references in readable `.dat.txt` files have matching files under `build/` after the build workflow.

#### Scenario: Build sprite output exists
- **WHEN** `decrypted/data/woodyEX.dat.txt` references `sprite\sys\woodyEX_0.bmp`
- **AND** `build/sprite/sys/woodyEX_0.bmp` exists
- **THEN** manual asset checks report the build asset as available

#### Scenario: Build sprite output is missing
- **WHEN** `decrypted/data/woodyEX.dat.txt` references `sprite\sys\woodyEX_0.bmp`
- **AND** `build/sprite/sys/woodyEX_0.bmp` does not exist
- **THEN** manual asset checks report the build asset as missing

### Requirement: Sprite Image Manual Checks
The workflow SHALL provide targeted manual check information for BMP sprite assets used by editable `.dat.txt` files.

#### Scenario: Sprite dimensions are reported
- **WHEN** manual asset checks inspect `sprite\sys\woodyEX_0.bmp`
- **THEN** the report includes the image width and height

#### Scenario: Sprite format is reported
- **WHEN** manual asset checks inspect `sprite\sys\woodyEX_0.bmp`
- **THEN** the report identifies the file format as BMP

#### Scenario: Black color-key cleanliness is reported
- **WHEN** manual asset checks inspect a BMP sprite asset
- **THEN** the report includes information useful for checking pure `RGB(0,0,0)` transparent background usage

### Requirement: Origin Remains Immutable During Asset Workflow
The workflow SHALL NOT write to `origin/` while preparing editable assets, copying build overlays, or running manual asset checks.

#### Scenario: Asset preparation keeps origin unchanged
- **WHEN** the user prepares editable assets from `origin/`
- **THEN** no file under `origin/` is written

#### Scenario: Asset build keeps origin unchanged
- **WHEN** the user builds asset overlays from `decrypted/`
- **THEN** no file under `origin/` is written

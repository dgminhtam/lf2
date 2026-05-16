## ADDED Requirements

### Requirement: Editable Mod Source Manifest
The workflow SHALL provide an editable mod source copy of LF2 plain manifest files under `decrypted/`, starting with `data/data.txt`, without modifying `origin/`.

#### Scenario: Prepare editable data manifest
- **WHEN** the user prepares the decrypted mod source from an original LF2 workspace
- **THEN** `decrypted/data/data.txt` exists with the same content as `origin/data/data.txt`
- **AND** `origin/data/data.txt` is not modified

#### Scenario: Build copies editable data manifest
- **WHEN** the user builds the mod output from `decrypted/`
- **THEN** `build/data/data.txt` is copied from `decrypted/data/data.txt`

### Requirement: Build Original Dat Files From Metadata
The workflow SHALL continue to build metadata-backed readable `.dat.txt` files from `decrypted/` into encrypted `.dat` files under `build/`.

#### Scenario: Build metadata-backed character file
- **WHEN** `decrypted/data/woody.dat.txt` has metadata in `decrypted/.lf2_dat_metadata.json`
- **AND** the user builds the mod output
- **THEN** the workflow writes encrypted output to `build/data/woody.dat`

### Requirement: Build Mod-Created Dat Files
The workflow SHALL build new mod-created readable `.dat.txt` files under `decrypted/` even when they did not exist in `origin/`.

#### Scenario: Build new duplicated character file
- **WHEN** `decrypted/data/woodyEX.dat.txt` exists without an origin-backed metadata record
- **AND** the file is buildable with supported LF2 prefix and encoding rules
- **AND** the user builds the mod output
- **THEN** the workflow writes encrypted output to `build/data/woodyEX.dat`

#### Scenario: Build new duplicated projectile file
- **WHEN** `decrypted/data/woodyEX_ball.dat.txt` exists without an origin-backed metadata record
- **AND** the file is buildable with supported LF2 prefix and encoding rules
- **AND** the user builds the mod output
- **THEN** the workflow writes encrypted output to `build/data/woodyEX_ball.dat`

### Requirement: Mod Metadata For New Dat Files
The workflow SHALL record or derive enough metadata for mod-created `.dat.txt` files to make later builds repeatable and distinguish them from origin-backed files.

#### Scenario: Metadata records mod-created file
- **WHEN** the workflow discovers a buildable `.dat.txt` file that is not present in origin-backed metadata
- **THEN** metadata or the build report identifies the file as mod-created
- **AND** the relative output path is recorded as the matching `.dat` path

### Requirement: Manifest Manual Check Uses Editable Source
The workflow SHALL inspect mod manifests from `decrypted/data/data.txt` when that file exists, falling back to `origin/data/data.txt` only when no editable manifest exists.

#### Scenario: Inspect new character reference
- **WHEN** `decrypted/data/data.txt` references `data\woodyEX.dat`
- **AND** `decrypted/data/woodyEX.dat.txt` exists
- **THEN** manifest manual checks treat the new character reference as available

#### Scenario: Report missing referenced readable dat
- **WHEN** `decrypted/data/data.txt` references `data\missing_mod.dat`
- **AND** `decrypted/data/missing_mod.dat.txt` does not exist
- **THEN** manifest manual checks report `data/missing_mod.dat` as missing from the editable mod source

### Requirement: Manifest ID Manual Check
The workflow SHALL report duplicate IDs inside LF2 manifest sections that require unique IDs.

#### Scenario: Duplicate object ID reported
- **WHEN** `decrypted/data/data.txt` contains two object entries with the same `id`
- **THEN** manual checks report the duplicate object ID and the affected entries

#### Scenario: Duplicate background ID reported
- **WHEN** `decrypted/data/data.txt` contains two background entries with the same `id`
- **THEN** manual checks report the duplicate background ID and the affected entries

### Requirement: Mod Build Manual Check Report
The workflow SHALL report whether each editable manifest reference has a corresponding build output and whether each readable `.dat.txt` file is buildable.

#### Scenario: Build output existence reported
- **WHEN** the user builds the mod output
- **AND** `decrypted/data/data.txt` references `data\woodyEX.dat`
- **THEN** manual checks can confirm `build/data/woodyEX.dat` exists

#### Scenario: Unbuildable readable file reported
- **WHEN** a readable `.dat.txt` file cannot be encoded or lacks required build metadata
- **THEN** the build or manual check report identifies the file and the reason it cannot be built

### Requirement: Origin Remains Immutable During Mod Build
The workflow SHALL NOT modify any file under `origin/` while preparing mod source, manually checking mod source, or building mod output.

#### Scenario: Mod source preparation keeps origin unchanged
- **WHEN** the user prepares editable mod source files
- **THEN** no file under `origin/` is written

#### Scenario: Mod build keeps origin unchanged
- **WHEN** the user builds mod output from `decrypted/`
- **THEN** no file under `origin/` is written

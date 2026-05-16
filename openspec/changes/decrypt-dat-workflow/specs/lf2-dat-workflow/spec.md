## ADDED Requirements

### Requirement: Immutable Original Data
The workflow SHALL treat `origin/` as read-only source data and MUST NOT overwrite original LF2 `.dat`, asset, recording, or executable files during decrypt, edit, manual check, or build operations.

#### Scenario: Decrypt all keeps origin unchanged
- **WHEN** the user runs the bulk decrypt workflow
- **THEN** all generated readable outputs are written outside `origin/`
- **AND** no file under `origin/` is modified

#### Scenario: Build keeps origin unchanged
- **WHEN** the user builds encrypted `.dat` files from readable outputs
- **THEN** game-ready outputs are written outside `origin/`
- **AND** no original `.dat` file is overwritten

### Requirement: Bulk Dat Discovery
The workflow SHALL discover every `.dat` file under `origin/` recursively, including files under `origin/data/` and background files under `origin/bg/`.

#### Scenario: Discover nested background data
- **WHEN** the user runs the bulk decrypt workflow
- **THEN** `.dat` files under nested background paths such as `origin/bg/sys/thv/bg.dat` are included

#### Scenario: Preserve discovered count
- **WHEN** discovery completes
- **THEN** the workflow reports the number of discovered `.dat` files

### Requirement: Relative Path Preservation
The workflow SHALL preserve each source file's path relative to `origin/` when writing readable and encrypted output trees.

#### Scenario: Character file output path
- **WHEN** `origin/data/woody.dat` is decrypted
- **THEN** the readable output path preserves `data/woody.dat` identity under the readable output tree

#### Scenario: Background file output path
- **WHEN** `origin/bg/sys/thv/bg.dat` is decrypted
- **THEN** the readable output path preserves `bg/sys/thv/bg.dat` identity under the readable output tree

### Requirement: LF2 Dat Decryption
The workflow SHALL decrypt LF2 `.dat` bytes using the repeating LF2 v2.x key `SiuHungIsAGoodBearBecauseHeIsVeryGood` and the byte transform `(encrypted_byte - key_byte) % 256`.

#### Scenario: Woody decrypts to readable data
- **WHEN** `origin/data/woody.dat` is decrypted
- **THEN** the readable content contains `<bmp_begin>` and `name: Woody`

#### Scenario: Background decrypts to readable data
- **WHEN** a background `.dat` file is decrypted
- **THEN** the readable content contains expected background fields such as `name:` and `width:`

### Requirement: Prefix Handling
The workflow SHALL omit non-editable LF2 encrypted prefix bytes from readable text outputs while retaining enough metadata to reconstruct encrypted `.dat` output.

#### Scenario: Prefix removed from readable output
- **WHEN** a standard LF2 data file is decrypted
- **THEN** the readable text begins at the detected editable content instead of random-looking prefix bytes

#### Scenario: Prefix metadata retained
- **WHEN** a readable file is produced
- **THEN** metadata records the source path and prefix information needed for re-encryption

### Requirement: Readable Encoding
The workflow SHALL produce readable text outputs suitable for inspection and editing, using explicit encoding behavior and reporting characters that cannot be safely round-tripped.

#### Scenario: Output is readable text
- **WHEN** a `.dat` file is decrypted successfully
- **THEN** the output can be opened as text and inspected with standard tools

#### Scenario: Unsafe encoding is reported
- **WHEN** edited readable content contains characters that cannot be encoded for LF2 output
- **THEN** the build workflow reports the file and does not silently corrupt the output

### Requirement: Re-Encryption Build Output
The workflow SHALL encrypt readable LF2 data back into game-ready `.dat` files under a separate build output tree using the inverse byte transform `(plain_byte + key_byte) % 256`.

#### Scenario: Build creates dat output
- **WHEN** the user builds from readable outputs
- **THEN** encrypted `.dat` files are written under the build output tree

#### Scenario: Unchanged round trip can match source
- **WHEN** readable content has not been edited and metadata is intact
- **THEN** re-encrypting the file can reproduce the original encrypted bytes for supported LF2 v2.x files

### Requirement: Manual Check Report
The workflow SHALL report decrypt, build, and manual check results with enough detail to identify processed files, failures, suspicious content, and output locations.

#### Scenario: Successful decrypt report
- **WHEN** bulk decrypt completes
- **THEN** the report includes processed count, success count, failure count, and readable output location

#### Scenario: Suspicious file report
- **WHEN** a decrypted file lacks expected editable content markers or fields
- **THEN** the report identifies the file as suspicious for manual inspection

### Requirement: Manifest Awareness
The workflow SHALL use `origin/data/data.txt` as a reference for expected game object and background paths when manually checking decrypted data availability.

#### Scenario: Manifest reference exists
- **WHEN** manual checks read a file path from `origin/data/data.txt`
- **THEN** the workflow checks that the referenced source file exists under `origin/`

#### Scenario: Missing manifest reference reported
- **WHEN** a manifest-referenced `.dat` file is missing
- **THEN** manual checks report the missing path

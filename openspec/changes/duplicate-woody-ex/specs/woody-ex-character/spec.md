## ADDED Requirements

### Requirement: Woody EX Character Data
The mod SHALL add Woody EX as a separate readable character data file under `decrypted/data/woodyEX.dat.txt`.

#### Scenario: Character file is duplicated
- **WHEN** the Woody EX change is implemented
- **THEN** `decrypted/data/woodyEX.dat.txt` exists
- **AND** it is based on `decrypted/data/woody.dat.txt`

#### Scenario: Character display name is changed
- **WHEN** `decrypted/data/woodyEX.dat.txt` is inspected
- **THEN** the character name is `WoodyEX`

### Requirement: Woody EX Projectile Data
The mod SHALL add Woody EX ball as a separate readable projectile data file under `decrypted/data/woodyEX_ball.dat.txt`.

#### Scenario: Projectile file is duplicated
- **WHEN** the Woody EX change is implemented
- **THEN** `decrypted/data/woodyEX_ball.dat.txt` exists
- **AND** it is based on `decrypted/data/woody_ball.dat.txt`

### Requirement: Woody EX Manifest Entries
The mod SHALL register Woody EX and Woody EX ball in the editable manifest `decrypted/data/data.txt` using IDs that do not collide with existing manifest entries.

#### Scenario: Character manifest entry exists
- **WHEN** `decrypted/data/data.txt` is inspected
- **THEN** it contains `id: 0  type: 0  file: data\woodyEX.dat`

#### Scenario: Projectile manifest entry exists
- **WHEN** `decrypted/data/data.txt` is inspected
- **THEN** it contains `id: 230  type: 3  file: data\woodyEX_ball.dat`

### Requirement: Woody EX Uses Separate Projectile Object
The duplicated Woody EX data SHALL spawn Woody EX ball with object ID `230` instead of original Woody ball object ID `206`.

#### Scenario: Character projectile spawns use Woody EX ball
- **WHEN** `decrypted/data/woodyEX.dat.txt` is inspected
- **THEN** Woody's original `oid: 206` projectile spawn references are changed to `oid: 230`

#### Scenario: Projectile rebound spawn uses Woody EX ball
- **WHEN** `decrypted/data/woodyEX_ball.dat.txt` is inspected
- **THEN** Woody ball's original self-spawn `oid: 206` reference is changed to `oid: 230`

### Requirement: Existing Woody Remains Unchanged
The mod SHALL NOT modify the original readable Woody data files while adding Woody EX.

#### Scenario: Original character data remains Woody
- **WHEN** the Woody EX change is implemented
- **THEN** `decrypted/data/woody.dat.txt` still contains `name: Woody`
- **AND** it does not become `WoodyEX`

#### Scenario: Original projectile data remains registered as 206
- **WHEN** the Woody EX change is implemented
- **THEN** the original manifest entry for `data\woody_ball.dat` remains `id: 206`

### Requirement: Build Outputs Include Woody EX
The mod build output SHALL include encrypted Woody EX data files and the updated manifest.

#### Scenario: Character build output exists
- **WHEN** the mod build workflow is run after implementing Woody EX
- **THEN** `build/data/woodyEX.dat` exists

#### Scenario: Projectile build output exists
- **WHEN** the mod build workflow is run after implementing Woody EX
- **THEN** `build/data/woodyEX_ball.dat` exists

#### Scenario: Build manifest includes Woody EX
- **WHEN** the mod build workflow is run after implementing Woody EX
- **THEN** `build/data/data.txt` contains the Woody EX character and projectile manifest entries

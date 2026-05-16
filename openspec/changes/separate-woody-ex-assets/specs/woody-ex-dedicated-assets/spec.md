## ADDED Requirements

### Requirement: WoodyEX Assets Live In Dedicated Folder
WoodyEX character-specific bitmap assets SHALL be stored under `decrypted/sprite/sys/woodyEX/` and built to `build/sprite/sys/woodyEX/`.

#### Scenario: Character sprite assets are copied into dedicated folder
- **WHEN** WoodyEX assets are separated
- **THEN** `decrypted/sprite/sys/woodyEX/woodyEX_0.bmp` exists
- **AND** `decrypted/sprite/sys/woodyEX/woodyEX_1.bmp` exists
- **AND** `decrypted/sprite/sys/woodyEX/woodyEX_2.bmp` exists

#### Scenario: Face and small portrait assets are copied into dedicated folder
- **WHEN** WoodyEX assets are separated
- **THEN** `decrypted/sprite/sys/woodyEX/woodyEX_f.bmp` exists
- **AND** `decrypted/sprite/sys/woodyEX/woodyEX_s.bmp` exists

### Requirement: WoodyEX Mirror Assets Are Separated
WoodyEX sprite sheet assets that have LF2 mirror companions MUST copy and rename the matching `_mirror.bmp` files into the same dedicated folder.

#### Scenario: Character sheet mirror assets exist
- **WHEN** WoodyEX assets are separated
- **THEN** `decrypted/sprite/sys/woodyEX/woodyEX_0_mirror.bmp` exists
- **AND** `decrypted/sprite/sys/woodyEX/woodyEX_1_mirror.bmp` exists
- **AND** `decrypted/sprite/sys/woodyEX/woodyEX_2_mirror.bmp` exists

#### Scenario: Projectile mirror asset exists
- **WHEN** WoodyEX projectile assets are separated
- **THEN** `decrypted/sprite/sys/woodyEX/woodyEX_ball_mirror.bmp` exists

### Requirement: WoodyEX Dat References Dedicated Assets
WoodyEX readable dat files SHALL reference WoodyEX-specific bitmap paths under `sprite\sys\woodyEX\`.

#### Scenario: Character dat references dedicated sprites
- **WHEN** `decrypted/data/woodyEX.dat.txt` is inspected
- **THEN** it contains `head: sprite\sys\woodyEX\woodyEX_f.bmp`
- **AND** it contains `small: sprite\sys\woodyEX\woodyEX_s.bmp`
- **AND** it contains `file(0-69): sprite\sys\woodyEX\woodyEX_0.bmp`
- **AND** it contains `file(70-139): sprite\sys\woodyEX\woodyEX_1.bmp`
- **AND** it contains `file(140-209): sprite\sys\woodyEX\woodyEX_2.bmp`

#### Scenario: Projectile dat references dedicated projectile sprite
- **WHEN** `decrypted/data/woodyEX_ball.dat.txt` is inspected
- **THEN** it contains `file(0-11): sprite\sys\woodyEX\woodyEX_ball.bmp`

### Requirement: WoodyEX Continues Sharing Global Assets
WoodyEX SHALL continue to share common/global LF2 assets such as sound files unless a later change explicitly separates them.

#### Scenario: Character sound references remain shared
- **WHEN** `decrypted/data/woodyEX.dat.txt` is inspected
- **THEN** existing `sound: data\*.wav` references remain under `data\`

#### Scenario: Projectile sound references remain shared
- **WHEN** `decrypted/data/woodyEX_ball.dat.txt` is inspected
- **THEN** `weapon_hit_sound`, `weapon_drop_sound`, and `weapon_broken_sound` references remain under `data\`

### Requirement: Dedicated Asset Rule Is Documented
The project guidance SHALL document that new character-specific assets belong in a dedicated subfolder and mirror files must be copied/renamed with their normal sheets.

#### Scenario: Project rule documents dedicated asset folders
- **WHEN** project rules are inspected
- **THEN** they state that new character-specific assets should be placed in a dedicated subfolder such as `sprite/sys/<characterName>/`

#### Scenario: Project rule documents mirror handling
- **WHEN** project rules are inspected
- **THEN** they state that `_mirror.bmp` files are required companions for sprite sheets that have mirror files

### Requirement: Build Includes WoodyEX Dedicated Assets
The build output SHALL include WoodyEX dedicated assets and updated encrypted dat files.

#### Scenario: Dedicated sprite assets are copied to build
- **WHEN** the build workflow is run after WoodyEX asset separation
- **THEN** `build/sprite/sys/woodyEX/woodyEX_0.bmp` exists
- **AND** `build/sprite/sys/woodyEX/woodyEX_0_mirror.bmp` exists
- **AND** `build/sprite/sys/woodyEX/woodyEX_ball.bmp` exists
- **AND** `build/sprite/sys/woodyEX/woodyEX_ball_mirror.bmp` exists

#### Scenario: Build dat resolves dedicated assets
- **WHEN** manual asset validation is run for WoodyEX after build
- **THEN** WoodyEX bitmap references resolve from `decrypted/`
- **AND** matching build assets are available under `build/`

### Requirement: Origin Remains Unchanged
WoodyEX asset separation SHALL NOT modify original Woody assets or any file under `origin/`.

#### Scenario: Original Woody assets remain unchanged
- **WHEN** WoodyEX assets are separated
- **THEN** files under `origin/sprite/sys/woody*.bmp` are not modified

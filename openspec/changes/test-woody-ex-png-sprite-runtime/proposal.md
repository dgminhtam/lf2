## Why

WoodyEX now has an AI-generated HD sprite sheet available as PNG, and we need a fast runtime spike to learn whether LF2 can load a `.png` sprite reference directly from a DAT file. Testing this before converting to BMP avoids guessing about engine format support.

## What Changes

- Add a narrow experiment that points WoodyEX frame range `0-69` at the existing HD PNG sheet.
- Copy the PNG sprite into the build asset tree so the runtime test has the referenced file available.
- Increase the corresponding `file(...)` `w` and `h` values from `79` to `158` while keeping `row: 10` and `col: 7`.
- Preserve the original WoodyEX BMP assets and keep the PNG test reversible.
- Document the manual game check result as supported, unsupported, or inconclusive.

## Capabilities

### New Capabilities
- `png-sprite-runtime-spike`: Defines the temporary runtime experiment for referencing PNG sprite sheets from LF2 DAT data.

### Modified Capabilities
- None.

## Impact

- Affects `decrypted/data/woodyEX.dat.txt` during implementation.
- Requires `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png` to be copied into the matching `build/` sprite folder for runtime testing.
- Uses the existing build workflow, but should avoid automated tests and broad validation unless explicitly requested.
- The experiment may fail if LF2 only supports BMP sprite sheets; that result is still useful and should lead back to BMP export for game-ready assets.

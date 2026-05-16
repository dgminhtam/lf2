## Why

We need a small, concrete modding step that proves the upgraded `decrypted/ -> build/` workflow can add a new playable character without touching `origin/`. Duplicating Woody into Woody EX gives a safe baseline character that can later be modified independently.

## What Changes

- Add `decrypted/data/woodyEX.dat.txt` as a duplicate of `decrypted/data/woody.dat.txt`.
- Add `decrypted/data/woodyEX_ball.dat.txt` as a duplicate of `decrypted/data/woody_ball.dat.txt`.
- Rename the duplicated character display name to `WoodyEX`.
- Give Woody EX a separate projectile object by changing Woody ball references from `oid: 206` to `oid: 230` inside the duplicated data only.
- Add manifest entries to `decrypted/data/data.txt`:
  - `id: 0  type: 0  file: data\woodyEX.dat`
  - `id: 230  type: 3  file: data\woodyEX_ball.dat`
- Build the new encrypted outputs under `build/data/` using the mod build workflow.
- Do not modify sprites, sounds, original Woody files, or `origin/`.

## Capabilities

### New Capabilities
- `woody-ex-character`: Adds Woody EX as a separate playable character and projectile data entry using existing Woody assets as the baseline.

### Modified Capabilities
- None.

## Impact

- Affected editable data: `decrypted/data/data.txt`, `decrypted/data/woodyEX.dat.txt`, and `decrypted/data/woodyEX_ball.dat.txt`.
- Affected build output: `build/data/data.txt`, `build/data/woodyEX.dat`, and `build/data/woodyEX_ball.dat` after running the build workflow.
- Existing Woody data, sprites, audio, and all files under `origin/` remain unchanged.

## 1. Preconditions

- [x] 1.1 Confirm `decrypted/data/data.txt` exists before editing the manifest.
- [x] 1.2 Confirm `decrypted/data/woodyEX.dat.txt` and `decrypted/data/woodyEX_ball.dat.txt` do not already exist.
- [x] 1.3 Confirm template character slot `0` and projectile slot `230` are available for this trial in `decrypted/data/data.txt`.

## 2. Duplicate Data Files

- [x] 2.1 Copy `decrypted/data/woody.dat.txt` to `decrypted/data/woodyEX.dat.txt`.
- [x] 2.2 Copy `decrypted/data/woody_ball.dat.txt` to `decrypted/data/woodyEX_ball.dat.txt`.
- [x] 2.3 Change the duplicated character name from `Woody` to `WoodyEX`.

## 3. Separate Projectile References

- [x] 3.1 In `woodyEX.dat.txt`, replace Woody ball projectile spawns from `oid: 206` to `oid: 230`.
- [x] 3.2 In `woodyEX_ball.dat.txt`, replace the self-spawn `oid: 206` with `oid: 230`.
- [x] 3.3 Manually inspect the duplicated files for remaining `oid: 206` references.

## 4. Manifest Registration

- [x] 4.1 Add `id: 0  type: 0  file: data\woodyEX.dat` to the object section in `decrypted/data/data.txt`.
- [x] 4.2 Add `id: 230  type: 3  file: data\woodyEX_ball.dat` to the projectile/object section in `decrypted/data/data.txt`.
- [x] 4.3 Manually inspect the surrounding Woody and Woody ball manifest entries for accidental edits.

## 5. Build Output

- [x] 5.1 Run the mod build workflow when requested so `build/data/woodyEX.dat` is generated.
- [x] 5.2 Run the mod build workflow when requested so `build/data/woodyEX_ball.dat` is generated.
- [x] 5.3 Confirm `build/data/data.txt` includes the Woody EX manifest entries after build.

## 6. Manual Checks

- [x] 6.1 Confirm original `decrypted/data/woody.dat.txt` remains named `Woody`.
- [x] 6.2 Confirm original `decrypted/data/woody_ball.dat.txt` remains registered through manifest ID `206`.
- [x] 6.3 Confirm no files under `origin/` were modified by this change.
- [x] 6.4 Skip automated tests unless explicitly requested.

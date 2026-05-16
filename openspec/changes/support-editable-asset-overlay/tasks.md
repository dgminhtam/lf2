## 1. Asset Overlay Scope

- [x] 1.1 Define supported editable asset extensions for LF2 build overlays, starting with `.bmp`, `.wav`, and `.wma`.
- [x] 1.2 Add path filtering so metadata files, `.dat.txt` sources, executables, recordings, and unrelated working files are not treated as asset overlays.
- [x] 1.3 Add path normalization helpers so LF2 backslash references and Windows paths resolve to safe relative workspace paths.

## 2. Source Preparation

- [x] 2.1 Extend the source preparation workflow or add a focused command for copying explicitly selected asset paths from `origin/` to `decrypted/`.
- [x] 2.2 Preserve existing editable assets under `decrypted/` by default and report them as skipped unless an explicit overwrite option is used.
- [x] 2.3 Report selected assets that do not exist under `origin/` without writing partial or misleading outputs.
- [x] 2.4 Manually check that preparing a selected sprite asset creates the matching `decrypted/sprite/...` file and does not modify `origin/`.

## 3. Build Overlay Copy

- [x] 3.1 Extend `encrypt-all` or the mod build workflow to copy supported asset overlays from `decrypted/` into matching paths under `build/`.
- [x] 3.2 Ensure existing `.dat.txt` encryption behavior remains separate from byte-for-byte asset copying.
- [x] 3.3 Include copied asset overlay paths in the build result report.
- [x] 3.4 Manually check that a selected editable asset under `decrypted/` is copied to `build/` during build.

## 4. Asset Reference Inspection

- [x] 4.1 Parse sprite references such as `head:`, `small:`, and `file(...)` from readable `.dat.txt` files for manual checks.
- [x] 4.2 Parse common audio references such as `sound:` from readable `.dat.txt` files if feasible in the same inspection pass.
- [x] 4.3 Resolve each asset reference against `decrypted/` first and `origin/` second, reporting the layer that satisfies it.
- [x] 4.4 When a `build/` path is provided, report whether each referenced asset exists under `build/`.
- [x] 4.5 Report missing referenced assets with normalized relative paths.

## 5. Sprite Manual Checks

- [x] 5.1 For BMP sprite assets, report width, height, and image format.
- [x] 5.2 Add a targeted color-key cleanliness check that helps inspect pure `RGB(0,0,0)` transparent background usage.
- [x] 5.3 Keep image checks informational so shared origin assets and experimental partial edits do not block dat builds.

## 6. Documentation

- [x] 6.1 Update `docs/create-new-character.md` with an optional section for duplicating sprite/head/small/projectile bitmap assets.
- [x] 6.2 Document how to point duplicated `.dat.txt` files at renamed sprite assets after the assets are copied.
- [x] 6.3 Document that this change adds the flow only and does not apply new assets to WoodyEX automatically.

## 7. Final Manual Review

- [x] 7.1 Manually inspect the new proposal, design, spec, and tasks for consistency with `origin` immutability.
- [x] 7.2 Manually inspect a no-character-mod asset overlay trial using a small selected asset.
- [x] 7.3 Confirm no files under `origin/` were modified by the implementation.

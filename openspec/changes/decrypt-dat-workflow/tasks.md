## 1. Baseline And Safety

- [x] 1.1 Confirm current workspace layout and count all `.dat` files under `origin/`.
- [x] 1.2 Update `AGENTS.md` to document `origin/`, `decrypted/`, and `build/` directory roles.
- [x] 1.3 Add generated output folders to ignore rules if repository ignore configuration exists.

## 2. Codec Module

- [x] 2.1 Create reusable LF2 dat codec functions for decrypt and encrypt byte transforms.
- [x] 2.2 Add prefix detection and metadata capture for standard LF2 v2.x `.dat` files.
- [x] 2.3 Add explicit text decode and encode helpers with clear error reporting.
- [x] 2.4 Add unit-level checks or fixture assertions for `woody.dat`, one weapon file, one projectile file, one background file, and `stage.dat`.

## 3. Bulk Decrypt Workflow

- [x] 3.1 Implement recursive `.dat` discovery under `origin/`.
- [x] 3.2 Implement `decrypt-all` output generation preserving relative paths under `decrypted/`.
- [x] 3.3 Write metadata/report output that records source path, output path, prefix information, source hash, and suspicious marker status.
- [x] 3.4 Verify the workflow includes both `origin/data/*.dat` and `origin/bg/**/*.dat`.

## 4. Build And Round Trip

- [ ] 4.1 Implement `encrypt-all` generation from `decrypted/` into `build/`.
- [ ] 4.2 Use recorded metadata to reconstruct supported LF2 `.dat` files with the correct prefix handling.
- [ ] 4.3 Add round-trip verification for unchanged files by comparing generated encrypted bytes to `origin/`.
- [ ] 4.4 Ensure build failures identify files with unsafe encoding or missing metadata.

## 5. Manifest Validation

- [ ] 5.1 Parse `origin/data/data.txt` for referenced object and background `.dat` paths.
- [ ] 5.2 Validate that manifest-referenced files exist under `origin/`.
- [ ] 5.3 Report missing files, unreadable files, and decrypted files that lack expected markers or fields.

## 6. Final Verification

- [ ] 6.1 Run bulk decrypt and inspect representative readable outputs.
- [ ] 6.2 Run build and round-trip verification on unchanged generated data.
- [ ] 6.3 Confirm no file under `origin/` was modified.
- [ ] 6.4 Record final commands and verification results in the implementation summary.

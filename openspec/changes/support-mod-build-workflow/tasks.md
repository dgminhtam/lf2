## 1. Source Layout

- [x] 1.1 Add tooling to prepare managed plain source files under `decrypted/`, starting with `data/data.txt`.
- [x] 1.2 Ensure source preparation copies from `origin/` only when the editable file is missing or when an explicit overwrite option is used.
- [x] 1.3 Document the updated role of `decrypted/data/data.txt` as the editable manifest source.

## 2. Dat Build Discovery

- [x] 2.1 Extend build discovery to scan all `*.dat.txt` files under `decrypted/`.
- [x] 2.2 Preserve existing metadata-backed build behavior for original decrypted files.
- [x] 2.3 Add support for mod-created `.dat.txt` files that do not have origin-backed metadata.
- [x] 2.4 Record or report derived metadata for mod-created `.dat.txt` files, including relative output path and source type.

## 3. Plain File Build Output

- [x] 3.1 Copy managed plain source files from `decrypted/` into matching paths under `build/` during mod build.
- [x] 3.2 Ensure `build/data/data.txt` is produced from `decrypted/data/data.txt` rather than from `origin/` when the editable manifest exists.

## 4. Manifest Manual Checks

- [x] 4.1 Update manifest inspection to prefer `decrypted/data/data.txt` when present.
- [x] 4.2 Parse object and background sections separately for ID uniqueness checks.
- [x] 4.3 Report duplicate object IDs and duplicate background IDs with enough context to locate the entries.
- [x] 4.4 Inspect manifest-referenced `.dat` files against readable files under `decrypted/`.
- [x] 4.5 Inspect whether manifest-referenced `.dat` files have matching encrypted outputs under `build/` after build.

## 5. Error Reporting

- [x] 5.1 Report readable `.dat.txt` files that cannot be encoded for LF2 output.
- [x] 5.2 Report readable `.dat.txt` files that cannot be built because metadata or derived prefix handling is unavailable.
- [x] 5.3 Separate build-blocking errors from warnings such as potentially unreferenced readable files.

## 6. Manual Checks

- [x] 6.1 Manually check preparing `decrypted/data/data.txt` does not modify `origin/`.
- [x] 6.2 Manually check a duplicated character source can be represented as a new `.dat.txt` and planned build output.
- [x] 6.3 Manually inspect duplicate IDs, missing manifest references, and missing build output reports.
- [x] 6.4 Review changed files and relevant command names without running automated tests.
- [x] 6.5 Confirm this change did not modify files under `origin/`.

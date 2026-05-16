# AGENTS.md

## Project Context

This workspace contains a Little Fighter 2 data/decryption workspace, not a conventional application source tree. Treat the original game assets and encrypted `.dat` files as source data.

Key files and folders:

- `origin/`: Immutable copy of original LF2 files. Do not edit generated outputs back into this tree.
- `decrypted/`: Generated readable `.dat.txt` files and decrypt metadata.
- `build/`: Generated game-ready encrypted `.dat` files.
- `tools/lf2_dat.py`: Reusable LF2 `.dat` codec and CLI workflow.
- `decrypt.py`: Compatibility wrapper around the LF2 `.dat` CLI.
- `origin/data/`: Original LF2 data files.
- `origin/sprite/`, `origin/bg/`, `origin/bgm/`, `origin/recording/`: Original LF2 assets.
- `README.md`: Minimal repository marker.

## Working Rules

- Do not overwrite files under `origin/` unless the user explicitly asks for that exact change.
- Do not overwrite original LF2 `.dat`, `.bmp`, `.wav`, `.wma`, `.lfr`, or `.exe` files unless the user explicitly asks for that exact change.
- When decrypting or transforming game files, write readable results under `decrypted/` and re-encrypted game output under `build/`.
- Put new character-specific assets under a dedicated subfolder such as `decrypted/sprite/sys/<characterName>/`, and reference them with matching LF2 paths such as `sprite\sys\<characterName>\...`.
- When splitting sprite sheets for a new character, copy and rename the matching `_mirror.bmp` companion files as well; LF2 uses those mirror images when the character faces left.
- Prefer `pathlib.Path` for Windows paths. Avoid hard-coded strings like `D:\lf2\data\woody.dat` because backslashes can become invalid escape sequences.
- Keep generated text files UTF-8 encoded unless the user asks for the original LF2 encoding.
- If decoding LF2 text data, `big5` with `errors="replace"` is a reasonable default for inspection.
- If decrypted data contains binary or unknown bytes, preserve a binary `.dat` output in addition to any readable `.txt` output.

## Optional Python Commands

This machine may not expose `python` directly. These commands are available when the user explicitly asks for a specific command; do not run them automatically as a default check:

```powershell
py tools\lf2_dat.py decrypt-all
py tools\lf2_dat.py prepare-mod-source
py tools\lf2_dat.py prepare-assets sprite/sys/woody_0.bmp
py tools\lf2_dat.py encrypt-all
py tools\lf2_dat.py verify
py tools\lf2_dat.py validate-manifest
py tools\lf2_dat.py validate-assets --dat data/woodyEX.dat.txt --build build
```

For the compatibility wrapper:

```powershell
py decrypt.py
```

If a command fails with `PermissionError` while writing under `D:\lf2`, rerun with the proper workspace permission.

## LF2 Dat Notes

Known LF2 v2.x data key:

```python
KEY = b"SiuHungIsAGoodBearBecauseHeIsVeryGood"
```

The usual byte transform for decryption is:

```python
(byte - KEY[index % len(KEY)]) % 256
```

The inverse transform for encryption is:

```python
(byte + KEY[index % len(KEY)]) % 256
```

Readable LF2 data often begins at markers such as:

- `<bmp_begin>`
- `<frame>`
- `<weapon_strength_list>`

LF2 v2.x `.dat` files usually have 123 encrypted prefix bytes before editable content. Keep the original file intact, trim the human-readable inspection output, and preserve prefix metadata so `build/` can be re-encrypted correctly.

## Manual Checks

Do not run automated tests, full decrypt/encrypt loops, `verify`, or `validate-manifest` by default. Treat command-based checks as user-directed tools: run them only when the user explicitly asks for a specific command.

For sprite or image changes, prefer targeted manual checks:

1. Confirm the edited file exists in the intended review or build folder.
2. Confirm width, height, and format match the intended LF2 use.
3. Inspect background color-key cleanliness, especially pure `RGB(0,0,0)` for transparent sprite backgrounds.
4. Open the image for visual comparison against the source.
5. If the user wants a gameplay check, copy or build only the relevant output and test it in LF2.

For DAT or manifest changes, prefer targeted manual checks:

1. Inspect only the changed readable text or relevant manifest lines.
2. Confirm referenced files exist in the expected source, review, or build location.
3. Check encoding-sensitive text manually when needed.
4. Confirm files under `origin/` were not modified unless the user explicitly requested that exact change.
5. Use LF2 itself as the final confidence check when game behavior matters.

Mod workflow notes:

- `decrypted/data/data.txt` is the editable manifest source after `prepare-mod-source`.
- `encrypt-all` builds metadata-backed `.dat.txt` files and newly added mod-created `.dat.txt` files into `build/`.
- Managed plain files such as `decrypted/data/data.txt` are copied into matching `build/` paths during `encrypt-all`.
- `validate-manifest --build build` can inspect editable manifest references, duplicate IDs, missing readable sources, and missing build outputs when explicitly requested.

For instruction or OpenSpec changes, use text search and review the matching lines manually. Existing tests and validation commands may remain in the repository as optional utilities, but their presence does not mean agents should run them automatically.

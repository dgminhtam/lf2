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
- Prefer `pathlib.Path` for Windows paths. Avoid hard-coded strings like `D:\lf2\data\woody.dat` because backslashes can become invalid escape sequences.
- Keep generated text files UTF-8 encoded unless the user asks for the original LF2 encoding.
- If decoding LF2 text data, `big5` with `errors="replace"` is a reasonable default for inspection.
- If decrypted data contains binary or unknown bytes, preserve a binary `.dat` output in addition to any readable `.txt` output.

## Python Commands

This machine may not expose `python` directly. Use:

```powershell
py tools\lf2_dat.py decrypt-all
py tools\lf2_dat.py encrypt-all
py tools\lf2_dat.py verify
py tools\lf2_dat.py validate-manifest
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

## Verification

After changing a script:

1. Run unit checks with `py -m unittest discover -s tests`.
2. Run bulk decrypt with `py tools\lf2_dat.py decrypt-all`.
3. Inspect representative files with `Get-Content -TotalCount`.
4. Run `py tools\lf2_dat.py encrypt-all` and `py tools\lf2_dat.py verify`.
5. Confirm files under `origin/` were not modified.

Example:

```powershell
py -m unittest discover -s tests
py tools\lf2_dat.py decrypt-all
Get-Content -Path decrypted\data\woody.dat.txt -TotalCount 20
py tools\lf2_dat.py encrypt-all
py tools\lf2_dat.py verify
Get-Item -Path origin\data\woody.dat
```

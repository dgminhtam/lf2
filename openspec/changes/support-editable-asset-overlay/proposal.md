## Why

The current mod workflow treats editable `.dat.txt` files and `data/data.txt` as source under `decrypted/`, but sprite and audio assets are still effectively edited from `origin/` or manually copied into `build/`. This makes future character visual edits easy to mix up with original LF2 assets and makes it hard to give duplicated characters independent images.

## What Changes

- Add an editable asset overlay workflow where selected plain assets from `origin/` can be copied into matching paths under `decrypted/` without modifying `origin/`.
- Extend the build workflow so supported assets under `decrypted/` are copied into matching paths under `build/`.
- Support sprite-focused mod files such as `.bmp` and common LF2 media assets such as `.wav` and `.wma`, while keeping encrypted `.dat` handling separate.
- Provide manual checks for asset references in readable `.dat.txt` files, missing editable assets, missing build assets, dimensions, format, and sprite color-key cleanliness.
- Keep this change flow-level only. It does not duplicate WoodyEX sprites or modify any specific character assets.

## Capabilities

### New Capabilities
- `lf2-editable-asset-overlay`: Covers preparing selected editable LF2 assets under `decrypted/`, copying those assets into `build/`, and manually checking asset references for future sprite/audio mods.

### Modified Capabilities
- None.

## Impact

- Affected tooling: `tools/lf2_dat.py` and CLI documentation for prepare/build/manual-check workflows.
- Affected source layout: `decrypted/` may contain selected editable asset files such as `sprite/sys/woodyEX_0.bmp`.
- Affected build output: `build/` receives copied asset overlays from `decrypted/` in addition to encrypted `.dat` outputs and managed plain text files.
- Affected documentation: the new-character guide should explain when to duplicate sprite assets and how to point `.dat.txt` files at the copied asset names.
- No changes to original files under `origin/`.

## Why

WoodyEX currently has separate `.dat` files but still points at Woody's sprite sheets, face, small portrait, and projectile bitmap. Before editing WoodyEX visuals, its character-specific assets need to be separated so future image changes do not affect original Woody.

## What Changes

- Copy WoodyEX-specific bitmap assets into a dedicated per-character subfolder under the editable asset overlay.
- Include both normal and `_mirror` sprite sheets for assets that have mirror files, because LF2 uses mirror images when the character faces left.
- Update WoodyEX readable data files so character sprites, face, small portrait, and projectile image reference the new WoodyEX asset paths.
- Keep common global assets, especially shared sound files such as `data\003.wav`, `data\020.wav`, etc., shared with the original game unless a later change explicitly separates audio.
- Add/update project rules and documentation so future new-character assets must live in a dedicated subfolder and mirror BMP files must be handled as part of the asset split.
- Build the updated outputs through the existing `decrypted/ -> build/` workflow.

## Capabilities

### New Capabilities
- `woody-ex-dedicated-assets`: Covers WoodyEX owning its character-specific bitmap assets in a dedicated subfolder while continuing to share global/common assets.

### Modified Capabilities
- None.

## Impact

- Affected editable assets: new files under `decrypted/sprite/sys/woodyEX/`.
- Affected readable data: `decrypted/data/woodyEX.dat.txt` and `decrypted/data/woodyEX_ball.dat.txt`.
- Affected build output: copied WoodyEX asset folder under `build/sprite/sys/woodyEX/`, encrypted WoodyEX dat outputs, and updated build dat references.
- Affected guidance/rules: `AGENTS.md` and `docs/create-new-character.md` should document the per-character asset folder and mirror-pair rule.
- No changes to `origin/`.

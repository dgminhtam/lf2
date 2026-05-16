## Context

WoodyEX has a dedicated editable asset folder and an AI-generated HD PNG sheet at `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png`. Current LF2 DAT sprite declarations reference BMP files, and no existing DAT text in the workspace references PNG, so PNG runtime support is unknown.

The experiment should be intentionally narrow: only WoodyEX frames `0-69` are changed, and the original BMP sheet remains available for immediate rollback.

## Goals / Non-Goals

**Goals:**
- Determine whether LF2 can load a PNG sprite sheet referenced directly by DAT.
- Ensure the referenced PNG exists in both editable source and build output paths.
- Test the larger `1600x1120` sheet with `w: 158 h: 158 row: 10 col: 7`.
- Keep the test reversible by touching only WoodyEX's editable DAT reference and build output.

**Non-Goals:**
- Do not convert the entire mod workflow to PNG.
- Do not update every WoodyEX sheet to HD.
- Do not make the PNG test game-ready beyond the minimal runtime spike.
- Do not scale hitboxes, anchors, weapon points, or all animation frames in this change.

## Decisions

- Reference the PNG directly in `decrypted/data/woodyEX.dat.txt` for `file(0-69)` during implementation.
  - Rationale: The question is whether LF2 itself accepts PNG, so testing via BMP conversion would not answer it.
  - Alternative considered: Export to BMP first. That remains the fallback if PNG fails.

- Keep `row: 10` and `col: 7`, and change only `w`/`h` from `79` to `158`.
  - Rationale: The PNG is exactly a 2x sheet, so cell metadata should match the scale factor while preserving frame layout.
  - Alternative considered: Leave `w`/`h` at `79`, but that would sample the sheet incorrectly and make the result hard to interpret.

- Copy the PNG into `build/sprite/sys/woodyEX/` before testing.
  - Rationale: A failed runtime load should indicate format support, not a missing file.
  - Alternative considered: Rely on `encrypt-all` asset overlay. Current supported asset overlays are BMP/WAV/WMA, so explicit PNG copying is safer for this spike.

## Risks / Trade-offs

- PNG is unsupported by LF2 -> Roll back the DAT reference to BMP and use BMP export for HD assets.
- Only frames `0-69` are enlarged -> Character may change size when animations use `woodyEX_1` or `woodyEX_2`; accept this for a format-support spike.
- Anchor and hitbox coordinates remain unscaled -> Visual/gameplay alignment may be wrong; do not treat this spike as final playable tuning.
- No mirror PNG is referenced by this direct DAT line -> If LF2 expects a matching mirror naming convention for PNG, the test may need a copied/flipped mirror PNG in build as a follow-up.

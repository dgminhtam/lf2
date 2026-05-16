## Context

WoodyEX currently has a generated HD PNG sheet at `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png`. A direct PNG DAT reference was tested through `test-woody-ex-png-sprite-runtime` and appeared not to load in LF2, even with the PNG copied into `build/`.

LF2's original assets are BMP-based, and the current mod workflow already handles BMP overlays. The next practical test is to keep PNG as the review/source format and convert the HD sheet into a BMP runtime asset.

## Goals / Non-Goals

**Goals:**
- Establish PNG as review/source and BMP as the first game-ready runtime format.
- Convert the `1600x1120` HD PNG into a same-size BMP sheet for `woodyEX_0`.
- Generate a matching mirror BMP for left-facing rendering.
- Update WoodyEX `file(0-69)` to reference the HD BMP with `w: 158 h: 158 row: 10 col: 7`.
- Build and copy all needed WoodyEX assets into `build/` for manual LF2 testing.
- Record whether 24-bit BMP works, and fall back to 8-bit indexed BMP only if needed.

**Non-Goals:**
- Do not complete all WoodyEX sheets in HD.
- Do not tune anchors, hitboxes, or attack boxes in this change.
- Do not convert the mod workflow to PNG runtime support.
- Do not overwrite `origin/` assets.

## Decisions

- Use PNG as the canonical review/source output from AI enhancement.
  - Rationale: PNG preserves the AI result cleanly and is easy to inspect.
  - Alternative considered: Keep only BMP outputs. That makes review and future edits less convenient.

- Use BMP for LF2 runtime references.
  - Rationale: LF2 appears not to load PNG references, and original LF2 sprite sheets are BMP.
  - Alternative considered: Keep trying PNG variants. That adds noise without evidence that the engine supports them.

- Try 24-bit BMP first.
  - Rationale: It preserves the HD colors better than 8-bit indexed conversion and is a straightforward test.
  - Alternative considered: Convert immediately to 8-bit indexed BMP. That may be more compatible but can damage the enhanced colors, so it should be the fallback if 24-bit fails.

- Keep the HD test scoped to `file(0-69)`.
  - Rationale: One sheet is enough to validate format support and basic size behavior before investing in all WoodyEX sheets.
  - Alternative considered: Convert all sheets now. That expands work before we know whether the format path is viable.

## Risks / Trade-offs

- 24-bit BMP is unsupported by LF2 -> Convert the same PNG source to an 8-bit indexed BMP and retest.
- Only one sheet is HD -> WoodyEX may jump between sizes when animations enter other sheet ranges; acceptable for the format spike.
- Anchors and hitboxes remain at original scale -> Visual alignment and gameplay collisions may be wrong; treat this as a render-format check, not final tuning.
- AI sheet may not preserve every frame perfectly -> Use the result only after visual review; keep original BMP available for rollback.

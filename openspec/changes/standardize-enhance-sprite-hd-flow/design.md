## Context

`enhance-sprite-hd` currently captures several discoveries from WoodyEX experiments: LF2 appears not to load PNG DAT references, `Format24bppRgb` BMP can load, 2x sheet/cell metadata makes the character render oversized, and near-black background pixels cause visible dirty halos because LF2 expects pure black color-key transparency.

The skill should stop treating 2x generation as the default path. The canonical path should let AI improve the whole sheet while preserving the original LF2 canvas, grid, and DAT metadata, then normalize and export a runtime BMP that LF2 can load.

## Goals / Non-Goals

**Goals:**
- Rewrite the skill workflow around an AI-first, LF2-safe enhancement path.
- Make original-size full-sheet AI enhancement the default.
- Keep 2x/supersampling as an explicit optional mode, not the default.
- Add helper scripts under the skill so conversion, cleanup, mirror creation, and validation are repeatable.
- Make the final runtime deliverable a 24-bit BMP plus `_mirror.bmp`.
- Require exact original sheet size and DAT `w`/`h` unless the user explicitly asks for an oversized experiment.
- Require pure `RGB(0,0,0)` background cleanup.

**Non-Goals:**
- Do not enhance WoodyEX assets in this change.
- Do not change any LF2 DAT files or build outputs in this change.
- Do not remove the existing preview script unless replacing it with an equivalent workflow helper.
- Do not introduce automated project test runs; rely on targeted manual checks.

## Decisions

- Default mode is original-size AI enhancement.
  - Rationale: It preserves game scale and avoids DAT/hitbox retuning.
  - Alternative considered: Default 2x enhancement. This can produce better source detail but created oversized runtime output when paired with larger `w`/`h`.

- PNG remains source/review, BMP is runtime.
  - Rationale: PNG is good for AI and cleanup, but LF2 runtime testing showed PNG DAT references did not work.
  - Alternative considered: Continue trying PNG variants. That is not the practical path for LF2.

- Runtime BMP should be `Format24bppRgb` first.
  - Rationale: LF2 accepted the 24-bit BMP spike, and it preserves color better than indexed conversion.
  - Alternative considered: Force 8-bit indexed BMP. Keep this only as fallback if a sheet fails in-game.

- Background cleanup is mandatory.
  - Rationale: AI output produced many near-black pixels; LF2 only treats pure black as transparent.
  - Alternative considered: Rely on visual prompt instructions to keep black pure. That is not reliable enough.

- Add small reusable PowerShell scripts to the skill.
  - Rationale: This workspace is Windows/PowerShell oriented, and the existing skill already uses a `.ps1` helper.
  - Alternative considered: Keep all conversion steps manual. That invites repeated mistakes with size, mirror, color-key, and format.

## Risks / Trade-offs

- AI may shift frames or alter poses -> Validate full-sheet layout and reject outputs that do not preserve frame count/order/positions.
- Original-size AI enhancement may be subtler than 2x supersampling -> Keep 2x as optional when the user wants a stronger redraw, then downsample back to original size.
- Color-key cleanup may accidentally remove dark sprite details -> Use near-black thresholding carefully and report threshold values in script output.
- PowerShell/System.Drawing behavior may vary by image format -> Validate dimensions, bpp, and black-background stats after export.
- 24-bit BMP might fail on some sheets despite the spike -> Keep 8-bit indexed BMP fallback as a documented branch.

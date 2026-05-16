## 1. Rewrite Skill Workflow

- [x] 1.1 Update `.codex/skills/enhance-sprite-hd/SKILL.md` so original-size full-sheet AI enhancement is the default LF2 path.
- [x] 1.2 Make PNG explicitly source/review/intermediate and BMP explicitly the LF2 runtime deliverable.
- [x] 1.3 Move 2x/supersampling into an optional branch that downscales back to original sheet size unless the user requests an oversized experiment.
- [x] 1.4 Add a clear LF2 pass/fail checklist covering exact dimensions, DAT `w`/`h`, BMP format, mirror presence, and pure black background.

## 2. Add Helper Scripts

- [x] 2.1 Add `scripts/inspect_lf2_sheet.ps1` to report image metadata, DAT `file(...)` metadata when provided, and color-key statistics.
- [x] 2.2 Add `scripts/prepare_lf2_ai_source.ps1` to create an AI-friendly source/review image without changing original sheet size by default.
- [x] 2.3 Add `scripts/normalize_lf2_ai_output.ps1` to normalize selected AI output back to target LF2 sheet dimensions.
- [x] 2.4 Add `scripts/clean_lf2_color_key.ps1` to clean near-black background contamination and flatten runtime output onto pure `RGB(0,0,0)`.
- [x] 2.5 Add `scripts/export_lf2_runtime_bmp.ps1` to export `Format24bppRgb` BMP and optionally produce an 8-bit indexed fallback later if needed.
- [x] 2.6 Add `scripts/make_lf2_mirror.ps1` to create matching `_mirror.bmp` files with the same dimensions and compatible format.
- [x] 2.7 Add `scripts/validate_lf2_runtime_sheet.ps1` to check dimensions, BMP format, mirror presence, DAT path expectations, and black-background cleanliness.

## 3. Document AI Prompting

- [x] 3.1 Update the skill prompt template so it requires exact original canvas size, grid, frame order, poses, silhouettes, and no upscale by default.
- [x] 3.2 Add a separate supersampling prompt note for optional 2x AI redraw followed by downsampling.
- [x] 3.3 Document rejection criteria for AI outputs that crop, shift, reorder, add, or remove frames.

## 4. Manual Verification

- [x] 4.1 Use targeted manual checks only; do not run automated tests or broad validation by default.
- [x] 4.2 Run script-level smoke checks on a known LF2 sheet only if needed to confirm the helpers execute.
- [x] 4.3 Confirm this change did not modify files under `origin/`; existing dirty `origin/data/ad1.txt` and `origin/data/control.txt` were already present and left untouched.

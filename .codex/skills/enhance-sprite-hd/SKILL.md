---
name: enhance-sprite-hd
description: AI-assisted HD enhancement workflow for entire sprites, full sprite sheets, game animation sheets, or specific local bitmap images when the user wants characters or objects to look clearer/sharper than mechanical resize can provide while preserving every frame, pose, silhouette, colors, identity, frame order, grid layout, and source style. Use for requests like "lam ro net nhan vat", "tang do phan giai sprite", "HD upscale image but keep original character", LF2 sprite sheets, BMP/PNG sprite frames, and full-sheet enhancement without test strips.
---

# Enhance Sprite HD

## Core Rule

Enhance the whole requested image or whole sprite sheet by default. Do not create partial sample strips during normal invocation; only make a partial sample if the user's current request explicitly asks for one. Mechanical resize, Scale2x, or nearest-neighbor only makes pixels bigger; use AI edit/redraw when the user wants real clarity, cleaner facial detail, separated hair strands, sharper clothing edges, or richer linework.

## Workflow

1. Inspect the source image and metadata first.
   - For LF2-style sheets, identify frame width, frame height, rows, columns, total frames, and background color.
   - Preserve the original file. Save outputs beside the source with explicit suffixes like `_hd_sheet_source.png` and `_hd_sheet_ai.png`.

2. Create a whole-sheet source preview when the source is small.
   - Use `scripts/make_sprite_sheet_preview.ps1` for fixed-grid sprite sheets or local BMP/PNG sheets.
   - Default to 2x preview scale for full sheets so AI sees more detail while the whole grid still fits.
   - Keep the entire sheet, all rows/columns, spacing, padding, and black background.

3. Load the full source sheet or full preview with `view_image` before AI editing.
   - Treat the whole image as the edit target/reference.
   - Keep the original sheet untouched.

4. Use the built-in image generation/edit tool for the HD pass.
   - Ask for faithful full-sheet enhancement, not redesign.
   - Require every frame, exact grid layout, exact frame order, exact pose/silhouette, colors, character identity, and black background.
   - Forbid missing frames, reordered frames, new objects, new weapons, new effects, text, backgrounds, or pose changes.
   - If the first result drops frames or changes the layout, run one stricter iteration emphasizing "preserve the full sheet grid exactly; enhance only detail."

5. Persist the generated result.
   - Generated images usually land under `$CODEX_HOME/generated_images`.
   - Copy the selected result into the project, for example `<source>_hd_sheet_ai.png`.
   - Report both whole-sheet source preview and AI output paths.

6. Validate visually.
   - Confirm the result includes the whole sheet, not a sample strip.
   - Confirm all frames remain present and in the original order.
   - Confirm the result is clearer than resize/Scale2x.
   - Confirm the same character remains recognizable and the background remains black or easy to isolate.
   - Treat the output as a full-sheet preview unless the user explicitly asks for a game-ready normalized sheet.

## Prompt Template

Use this as the starting point and adapt character/color details from the source:

```text
Enhance this entire sprite sheet into sharper HD game sprites while preserving every frame, the exact grid layout, frame order, poses, silhouettes, proportions, black background, original character identity, and original game-sprite style. Preserve the character's key colors, costume details, weapons, and effects only where they already appear. Add moderate clean line detail and clearer facial, hair, clothing, hands, shoes, weapon, and effect definition. Do not remove, reorder, merge, or add frames. Do not invent new poses, weapons, effects, text, glow, background elements, shadows, or redesign the character. Keep the result as one complete full sprite sheet on a pure black background. Make it visibly clearer than the source but still faithful to the original sprite aesthetic.
```

## Game-Ready Caution

AI output is usually not immediately game-ready. Before using it in an engine, normalize each frame into a fixed cell size, restore a consistent grid, clean the background/alpha, and update metadata such as frame width/height only after verifying animation alignment.

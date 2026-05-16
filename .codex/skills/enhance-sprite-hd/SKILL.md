---
name: enhance-sprite-hd
description: Deterministic LF2 sprite enhancement workflow for entire sprites, full sprite sheets, game animation sheets, or specific local bitmap images when the user wants characters or objects to look clearer/sharper while preserving every frame, pose, silhouette, colors, identity, frame order, grid layout, and source style. Uses alpha/transparent working images for cleanup, then exports LF2-compatible 24bpp RGB BMP runtime sheets. AI is optional only when explicitly requested.
---

# Enhance Sprite HD

## Core Rule

Enhance the whole requested image or whole sprite sheet by default. Do not create partial sample strips during normal invocation; only make a partial sample if the user's current request explicitly asks for one. For LF2 runtime assets, the default path is deterministic non-AI cleanup with transparent/alpha working images, then 24bpp RGB BMP output on pure black background. AI enhancement is optional and advanced because it can shift poses, change silhouettes, add details, or alter frame layout.

## Workflow

1. Inspect the source image and LF2 metadata first.
   - For LF2 sheets, identify source sheet width/height, DAT `w`/`h`, `row`, `col`, frame range, total frames, BMP bit depth/compression, alpha presence, and background cleanliness.
   - Use `scripts/inspect_lf2_sheet.ps1` when working with LF2 sheets.
   - Preserve the original file. Save working/review/runtime files beside the editable asset, never under `origin/`.

2. Convert the source sheet to a 32bpp ARGB working image.
   - Use `scripts/convert_lf2_argb_working.ps1`.
   - Keep the original canvas size and DAT `w`/`h` for normal LF2 runtime.
   - Do not make the character larger unless the user explicitly asks for a size experiment.

3. Extract alpha from the black background.
   - Use `scripts/extract_lf2_alpha_from_black.ps1`.
   - Use a background-connected flood fill from sheet or cell edges so dark subject details such as hair, boots, pants, and shadows are preserved.
   - Avoid global "all near-black becomes transparent" cleanup unless the user explicitly wants a destructive experiment.

4. Clean/decontaminate sprite edges.
   - Use `scripts/clean_lf2_alpha_edges.ps1`.
   - Remove black matte halos around visible pixels while preserving the existing silhouette.
   - Keep fully transparent background pixels transparent.

5. Apply mild deterministic enhancement.
   - Use `scripts/enhance_lf2_argb_sprite.ps1`.
   - Apply light sharpening, local contrast, and color cleanup only to visible sprite pixels.
   - Keep pose, silhouette, frame layout, sheet size, and character identity unchanged.
   - Optional tiny upscale/downsample is allowed only as a deterministic quality pass and must return to the original dimensions.

6. Export LF2 runtime assets.
   - Use `scripts/export_lf2_runtime_bmp.ps1` to export 24bpp RGB BMP by default.
   - Keep the transparent working image until export, then flatten transparent pixels to pure black because 24bpp BMP cannot store alpha.
   - Use `scripts/make_lf2_mirror.ps1` to create/update the matching `_mirror.bmp` as 24bpp RGB BMP.
   - Keep LF2 DAT references pointing to `.bmp`, not `.png`.
   - Use 32bpp ARGB BMP only as an explicit compatibility experiment, not as the normal LF2 runtime target.

7. Validate manually before building or handing off.
   - Use `scripts/validate_lf2_runtime_sheet.ps1` for targeted checks.
   - Confirm exact dimensions, 24bpp BMP bit depth, pure-black runtime background, DAT `file(...)` path and `w`/`h`, and mirror presence.
   - If checking intermediate files, confirm alpha/transparent cleanup before runtime flattening.
   - Use LF2 itself as the final confidence check when runtime behavior matters.

## Optional AI Lane

Use AI only when the user explicitly asks for AI detail enhancement or redesign. For LF2 production work, prefer deterministic ARGB cleanup first.

If AI is used:

- Keep exact original canvas size unless the user asks for a source/review supersample.
- Preserve exact grid layout, frame order, frame positions, poses, silhouettes, proportions, character identity, and LF2 sprite style.
- Reject outputs that crop, shift, reorder, merge, add, or remove frames.
- Reject outputs that change character identity, pose language, weapon/effect inventory, or add scene elements.
- Normalize back to the intended LF2 target size before runtime export.

## Game-Ready Caution

Intermediate output is not automatically game-ready. Before using it in LF2, preserve the original sheet dimensions, preserve DAT `w`/`h`, validate alpha/BMP format, and update mirror assets.

## LF2 Game-Ready Output

For Little Fighter 2 sheets, the preferred runtime output is 24bpp RGB BMP with a pure black background. Transparent/alpha images are still useful for working and review files because they make edge cleanup cleaner, but LF2 DAT sprite references should point to runtime `.bmp` files.

- Do not leave LF2 DAT files pointing at `.png` for runtime tests; direct PNG references have been observed not to work.
- Convert final runtime sheets to BMP and create/update matching `_mirror.bmp`.
- Prefer keeping the original sheet dimensions and DAT `w`/`h` values for normal character size. For example, if the source sheet is `800x560` with `w: 79 h: 79 row: 10 col: 7`, produce a game-ready BMP at `800x560` and keep `w: 79 h: 79`.
- If a deterministic upscale/downsample pass is used, the runtime BMP must still return to the original sheet dimensions unless the user explicitly requests an oversized experiment.
- Extract alpha from background-connected black/near-black pixels instead of deleting all dark pixels globally, then flatten alpha to pure black only at runtime export.
- `Format24bppRgb` BMP is the primary LF2 output. Do not use 32bpp ARGB BMP by default because this LF2 build has been observed not to load it reliably.
- Before building, manually confirm exact dimensions, DAT `file(...)` path, `w`/`h`, mirror presence, 24bpp bit depth, and pure-black background cleanliness.

## Helper Scripts

- `scripts/inspect_lf2_sheet.ps1`: report image metadata, optional DAT `file(...)` metadata, and color-key statistics.
- `scripts/convert_lf2_argb_working.ps1`: convert source sheets to original-size 32bpp ARGB working images.
- `scripts/extract_lf2_alpha_from_black.ps1`: extract alpha from background-connected black/near-black pixels.
- `scripts/clean_lf2_alpha_edges.ps1`: clean/decontaminate edge pixels while preserving silhouette.
- `scripts/enhance_lf2_argb_sprite.ps1`: apply mild sharpening, local contrast, and color cleanup to visible pixels.
- `scripts/export_lf2_runtime_bmp.ps1`: export `Format24bppRgb` BMP on pure black by default; use explicit ARGB mode only for experiments.
- `scripts/make_lf2_mirror.ps1`: create a matching horizontal `_mirror.bmp` as 24bpp RGB runtime output by default.
- `scripts/validate_lf2_runtime_sheet.ps1`: check dimensions, BMP format, mirror consistency, DAT path expectations, and pure-black runtime background cleanliness.

## LF2 Pass/Fail Checklist

- The runtime image is BMP, preferably 24bpp RGB.
- The runtime image dimensions match the intended LF2 target size.
- Normal-size character work keeps the original DAT `w`/`h`, `row`, and `col`.
- DAT `file(...)` references `.bmp`, not `.png`.
- A matching `_mirror.bmp` exists and has the same dimensions/format.
- Working images may use alpha/transparent background, but runtime BMPs are flattened to pure black.
- Pure black runtime background is clean and edge halos are reduced.
- Enhancement preserved every frame, order, pose, silhouette, and sheet layout.
- No files under `origin/` were modified.

## LF2 Increased-Cell Experiment

Use this optional branch only when the goal is to intentionally test a Little Fighter 2 character at a larger sprite size, such as turning one `800x560` sheet with `w: 79 h: 79 row: 10 col: 7` into a `1600x1120` sheet with `w: 158 h: 158 row: 10 col: 7`. This makes the character render larger in-game and is not the normal HD cleanup path.

- Work only under the character's editable asset folder, for example `decrypted/sprite/sys/<character>/`. Never overwrite `origin/`.
- Pick one explicit scale factor first, usually `2x`, and apply it consistently to the sheet size and LF2 `w`/`h` values.
- Keep `row` and `col` unchanged unless the sprite sheet layout is intentionally redesigned.
- Preserve the whole sheet layout, frame order, black background, and all empty padding areas. Do not crop frames tightly.
- Generate or update the matching `_mirror.bmp` for every changed sheet because LF2 uses mirror images when the character faces left.
- Treat PNG or ARGB images as review/source formats. For a game-ready LF2 test, export back to 24bpp RGB BMP and keep the referenced DAT path as `.bmp`.
- For a quick visual spike, it is acceptable to update only the changed sheet, its mirror, and the matching `file(...) w:/h:` declaration, then test in-game.
- For a playable result, scale frame pixel coordinates in the affected frames by the same factor: `centerx`, `centery`, `bdy`, `itr`, `wpoint`, `opoint`, and `cpoint` where present.
- After normalizing output, manually confirm exact dimensions, pure black background cleanliness, mirror presence, and DAT references before building.

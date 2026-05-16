## Context

WoodyEX experiments showed several useful constraints: direct PNG DAT references are not reliable, 24-bit BMP can load, oversized `w`/`h` makes the character too large, and AI redraw can introduce small frame errors. The preferred direction is now a deterministic enhancement flow that does not invent details or change animation content.

The new default should use 32bpp ARGB BMP output because transparent backgrounds make edge cleanup cleaner than black color-key flattening, and the user has verified that transparent BMP backgrounds work in LF2.

## Goals / Non-Goals

**Goals:**
- Make non-AI 32bpp ARGB enhancement the default LF2 sprite flow.
- Preserve source sheet dimensions, cell layout, and DAT `w`/`h`.
- Convert source BMPs into 32bpp ARGB working images.
- Extract black/near-black background into alpha using a background-connected mask.
- Clean and decontaminate black matte halos on sprite edges.
- Apply mild sharpening, local contrast, and color cleanup only to visible sprite pixels.
- Optionally allow a tiny deterministic upscale/downsample pass that returns to original dimensions.
- Export 32bpp ARGB BMP runtime output plus matching alpha-preserving mirror BMP.

**Non-Goals:**
- Do not use AI in the default flow.
- Do not modify any character assets in this change.
- Do not change DAT frame coordinates, hitboxes, anchors, or sheet metadata.
- Do not use 2x runtime output or resize the character in-game.
- Do not remove the existing AI notes entirely; demote AI to optional/advanced.

## Decisions

- Use 32bpp ARGB BMP as the primary runtime output.
  - Rationale: Transparent BMP backgrounds have been verified by the user and avoid color-key halo problems.
  - Alternative considered: Pure black 24-bit BMP. Keep as fallback for compatibility, but it is less convenient for edge cleanup.

- Extract alpha from background-connected black/near-black regions.
  - Rationale: Flood-fill from sheet/cell edges avoids deleting dark sprite details inside hair, boots, pants, or shadows.
  - Alternative considered: Convert every near-black pixel to alpha. That can erase real sprite details.

- Enhance RGB only on visible sprite pixels.
  - Rationale: Sharpening or contrast on transparent background can create halos.
  - Alternative considered: Apply filters to the whole image. That risks background artifacts.

- Use mild deterministic filters.
  - Rationale: LF2 sprites are tiny; aggressive filters can look crunchy or shift pixel readability.
  - Alternative considered: AI redraw. Keep optional, but not default.

- Mirror generation must preserve alpha.
  - Rationale: LF2 uses mirror images for left-facing rendering, and transparent edge quality must match the normal sheet.
  - Alternative considered: Mirror after flattening to black. That loses alpha benefits.

## Risks / Trade-offs

- ARGB BMP compatibility may vary across LF2 versions -> Keep pure-black BMP export as fallback.
- Alpha extraction may remove dark sprite details -> Use background-connected flood-fill rather than global threshold.
- Mild filters may not visibly improve enough -> Allow configurable strength and optional tiny upscale/downsample while preserving final dimensions.
- System.Drawing BMP alpha behavior can be inconsistent -> Validate actual alpha channel and BMP bit depth after export.
- Existing skill wording may still imply AI-first enhancement -> Rewrite default workflow and move AI to an optional advanced section.

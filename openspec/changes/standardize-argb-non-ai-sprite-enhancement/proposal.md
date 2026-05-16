## Why

The latest LF2 sprite experiments show that cautious deterministic processing is a better default than AI redraw: LF2 can use BMP output, transparent/alpha backgrounds are useful for removing black halos, and AI-generated details can introduce small but costly animation errors. The `enhance-sprite-hd` skill should standardize a non-AI 32bpp ARGB enhancement flow that improves clarity and edge quality without changing poses, silhouettes, or frame layout.

## What Changes

- Make deterministic 32bpp ARGB enhancement the default LF2 sprite improvement flow.
- Convert original BMP sheets into 32bpp ARGB working images.
- Extract black/near-black background into alpha transparency.
- Clean and decontaminate edges to remove black matte halos.
- Apply mild RGB-only sharpening, local contrast, and color cleanup within the sprite subject.
- Allow optional tiny upscale/downsample as a controlled deterministic quality pass, not a size-changing runtime output.
- Export 32bpp ARGB BMP runtime sheets plus matching `_mirror.bmp`.
- Keep DAT `file(...)`, sheet dimensions, and `w`/`h` unchanged unless the user explicitly asks for a size experiment.
- Demote AI enhancement to an optional advanced lane, not the default.

## Capabilities

### New Capabilities
- `argb-non-ai-sprite-enhancement`: Defines the standard deterministic LF2 sprite enhancement flow using 32bpp ARGB BMP output, alpha background extraction, edge cleanup, mild sharpening, color cleanup, and mirror generation.

### Modified Capabilities
- None.

## Impact

- Affects `.codex/skills/enhance-sprite-hd/SKILL.md`.
- Adds or updates helper scripts under `.codex/skills/enhance-sprite-hd/scripts/`.
- Does not modify actual game sprites, DAT files, or build outputs during proposal.
- Supersedes the recently proposed masked AI lane as the primary direction; masked AI can remain a later optional idea if needed.

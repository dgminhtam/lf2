## 1. Update Skill Direction

- [x] 1.1 Update `.codex/skills/enhance-sprite-hd/SKILL.md` so deterministic 32bpp ARGB enhancement is the default LF2 path.
- [x] 1.2 Demote AI enhancement to an optional advanced section, not the default workflow.
- [x] 1.3 Document the standard pipeline: BMP source -> 32bpp ARGB -> background alpha extraction -> edge decontamination -> mild sharpen -> local contrast -> color cleanup -> optional tiny upscale/downsample -> ARGB BMP + mirror.
- [x] 1.4 Document that normal output preserves original sheet dimensions and DAT `w`/`h`.
- [x] 1.5 Document pure-black BMP fallback for compatibility if ARGB BMP fails in-game.

## 2. Add Or Update Helper Scripts

- [x] 2.1 Add or update a script to convert LF2 BMP sheets into 32bpp ARGB working images.
- [x] 2.2 Add or update a script to extract alpha from black/near-black background using background-connected flood fill.
- [x] 2.3 Add or update a script to clean/decontaminate black matte edge pixels while preserving subject silhouette.
- [x] 2.4 Add a deterministic enhancement script for mild sharpening, local contrast, and color cleanup on visible sprite pixels.
- [x] 2.5 Update runtime BMP export to support 32bpp ARGB BMP output and pure-black fallback output.
- [x] 2.6 Update mirror generation to preserve alpha in 32bpp ARGB BMP files.
- [x] 2.7 Update validation to report alpha presence, bit depth, dimensions, mirror consistency, and DAT path expectations.

## 3. Verification

- [x] 3.1 Run PowerShell parser checks for updated scripts.
- [x] 3.2 Run targeted smoke checks on copied files under `build/tmp/`, not on production assets.
- [x] 3.3 Confirm no files under `origin/` are modified by this change.
- [x] 3.4 Do not run automated tests, full build loops, or broad validation by default.

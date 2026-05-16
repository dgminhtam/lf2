## Why

The current `enhance-sprite-hd` skill has accumulated useful LF2 lessons, but the workflow is still easy to misread as "upscale first, then make it game-ready." We now know LF2 can load 24-bit BMP, does not appear to load PNG DAT references, and normal character scale requires preserving the original sheet size and DAT `w`/`h`, so the skill needs a cleaner AI-first but LF2-safe standard flow.

## What Changes

- Standardize the skill around an AI enhancement pipeline that starts from LF2-compatible source assets and ends in runtime-ready BMP output.
- Make original-size full-sheet AI enhancement the default path.
- Keep 2x/supersample enhancement as an optional path, followed by downsampling to the original sheet size unless the user explicitly wants an oversized experiment.
- Require final runtime output to be `Format24bppRgb` BMP first, with an 8-bit indexed BMP fallback only if LF2 fails a specific sheet.
- Require pure `RGB(0,0,0)` color-key background cleanup to avoid near-black halos.
- Require `_mirror.bmp` output for every changed LF2 sprite sheet.
- Add reusable skill scripts for inspect, AI-source preparation, output normalization, color-key cleanup, BMP export, mirror generation, and runtime validation.
- Document pass/fail criteria so future sprite enhancement work can distinguish AI quality issues from LF2 format/size issues.

## Capabilities

### New Capabilities
- `standardized-lf2-ai-sprite-enhancement`: Defines the canonical skill workflow for AI-enhanced LF2 sprite sheets with BMP runtime output, exact-size normalization, color-key cleanup, and mirror asset generation.

### Modified Capabilities
- None.

## Impact

- Affects `.codex/skills/enhance-sprite-hd/SKILL.md`.
- Adds helper scripts under `.codex/skills/enhance-sprite-hd/scripts/`.
- Does not change game assets, DAT files, or build outputs during proposal.
- Provides the basis for later WoodyEX sprite work to use the same repeatable enhancement path instead of ad hoc PNG/BMP experiments.

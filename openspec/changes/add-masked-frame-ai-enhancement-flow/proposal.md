## Why

Whole-sheet AI enhancement can improve sprite clarity, but it also risks shifting poses, adding extra details, changing silhouettes, or leaking new pixels into neighboring frames. The `enhance-sprite-hd` skill needs a safer optional AI lane that constrains AI work to individual LF2 cells and rejects outputs that do not preserve layout.

## What Changes

- Add a masked per-frame/per-cell AI enhancement flow to the `enhance-sprite-hd` skill.
- Split LF2 sheets into fixed-size cells based on DAT `w`/`h`, `row`, `col`, and frame range.
- Create a mask for each cell from the existing character/effect silhouette.
- Lock each AI input/output canvas to the exact cell size.
- Restrict AI enhancement to the masked subject area only.
- Forbid silhouette changes, pose changes, extra objects, new effects, and pixels outside the allowed mask expansion.
- Compare each AI output against the source cell for size, alpha/silhouette, bounding box, and out-of-mask pixels.
- Reject or retry frames that fail validation instead of merging them into the sheet.
- Rebuild the full sheet only from accepted cells, then continue through runtime export and mirror generation.

## Capabilities

### New Capabilities
- `masked-frame-ai-enhancement`: Defines the optional cautious AI lane for enhancing LF2 sprite sheets cell-by-cell with masks, validation, rejection, and sheet reconstruction.

### Modified Capabilities
- None.

## Impact

- Affects `.codex/skills/enhance-sprite-hd/SKILL.md`.
- Adds helper scripts under `.codex/skills/enhance-sprite-hd/scripts/` for splitting cells, mask generation, output comparison, and sheet reconstruction.
- Does not modify game assets, DAT files, or build outputs during proposal.
- Complements the current non-AI/default cleanup flow; it does not replace deterministic enhancement as the safer default.

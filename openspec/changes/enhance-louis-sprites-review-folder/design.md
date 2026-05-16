## Context

The LF2 workspace treats `origin/` as immutable source assets and `build/` as generated playable output. Louis sprite enhancement should follow that boundary: AI-enhanced sheets need a place to be inspected before any later game-ready conversion updates `build/sprite/sys/`.

Louis has two character data files, `louis.dat` and `louisEX.dat`, plus related armor objects `weapon10.dat` and `weapon11.dat`. Their sprite references point to full BMP sprite sheets under `origin/sprite/sys/`. Mirror BMPs are exact horizontal flips of the non-mirror sheets, so mirror assets can be generated mechanically after the non-mirror sheet is approved.

## Goals / Non-Goals

**Goals:**
- Create a dedicated review output structure at `review/louis-hd/`.
- Stage whole-sheet source previews and AI-enhanced previews for Louis, LouisEX, and Louis armor sprites.
- Preserve all original sprite sheets under `origin/`.
- Keep review outputs separate from playable `build/` assets until the user approves them.
- Record enough manifest metadata to compare source dimensions, output paths, and mirror derivation.

**Non-Goals:**
- Do not replace files in `origin/sprite/sys/`.
- Do not update `build/sprite/sys/` during the review-staging step.
- Do not modify DAT metadata or frame dimensions until a later game-ready integration step.
- Do not produce partial sample strips unless the user explicitly asks for them.

## Decisions

1. Use `review/louis-hd/` as the staging root.
   - Rationale: The folder name communicates that outputs are review artifacts, not original source data or final build data.
   - Alternative considered: `build/review/louis-hd/`. This keeps generated files under an ignored build tree, but it makes the review output look like part of the playable build pipeline too early.

2. Split review outputs by purpose.
   - `review/louis-hd/source-preview/` stores 2x whole-sheet PNG previews generated from original BMPs.
   - `review/louis-hd/ai-preview/` stores AI-enhanced whole-sheet outputs for user review.
   - `review/louis-hd/mirror-preview/` stores mechanically flipped mirror outputs derived from approved AI previews.
   - `review/louis-hd/manifest.json` records source paths, dimensions, frame metadata, output paths, and mirror relationships.

3. Run AI enhancement only on non-mirror source sheets.
   - Rationale: Existing mirror BMPs are pixel-perfect flips. Enhancing each direction independently would risk left/right style drift.
   - Alternative considered: Enhance every BMP separately. This gives AI more direct input files, but makes visual consistency harder to control.

4. Treat AI outputs as preview assets until approved.
   - Rationale: AI image edits can shift grid alignment, background values, or frame content. Approval and manual checks should happen before game-ready normalization.
   - Alternative considered: Write directly into `build/sprite/sys/`. This is faster but mixes experimental art with playable output.

5. Preserve whole-sheet layout during enhancement.
   - Rationale: The `enhance-sprite-hd` workflow requires full sheets, exact frame order, exact poses, black background, and no invented effects or objects. That matches LF2 sprite data expectations.

## Risks / Trade-offs

- AI may alter frame count or grid alignment -> Manually check each output visually and against manifest dimensions before approval.
- AI may introduce non-black background pixels -> Treat review output as preview; clean and normalize backgrounds during later integration.
- HD output may not fit original BMP dimensions -> Do not update DAT metadata during staging; resolve scale/cell size only in the later game-ready step.
- Multiple AI passes can create inconsistent style -> Process full sheets with consistent prompts and generate mirrors mechanically.
- Review assets may be large -> Keep them outside `origin/` and document their staging purpose clearly.

## Migration Plan

1. Implement the review-staging workflow and generate `review/louis-hd/` outputs.
2. User reviews `ai-preview/` and derived `mirror-preview/`.
3. Approved outputs are normalized in a later integration change before copying to `build/sprite/sys/`.
4. Rollback for staging is simple: delete or regenerate `review/louis-hd/`; no source files or build files are replaced.

## Open Questions

- Should the later integration preserve original BMP dimensions exactly, or allow larger HD sheets with corresponding DAT metadata updates?
- Should `review/` be committed, ignored, or treated as a local artifact folder after the first generated outputs exist?

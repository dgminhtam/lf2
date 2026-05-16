## 1. Staging Setup

- [x] 1.1 Create `review/louis-hd/source-preview/`, `review/louis-hd/ai-preview/`, and `review/louis-hd/mirror-preview/`.
- [x] 1.2 Build the initial manifest from `louis.dat`, `louisEX.dat`, `weapon10.dat`, and `weapon11.dat` sprite references.
- [x] 1.3 Record source BMP dimensions, checksums, frame metadata, and mirror relationships in `review/louis-hd/manifest.json`.
- [x] 1.4 Confirm the setup step does not modify files under `origin/` or replace files under `build/sprite/sys/`.

## 2. Source Preview Generation

- [x] 2.1 Generate whole-sheet 2x PNG source previews for all non-mirror Louis, LouisEX, and armor source BMPs.
- [x] 2.2 Save source previews under `review/louis-hd/source-preview/` using names that map clearly to the original BMP files.
- [x] 2.3 Update the manifest with source preview paths and pending review status.

## 3. AI Enhancement Preview

- [ ] 3.1 Load each whole-sheet source preview before enhancement and use the faithful full-sheet sprite enhancement prompt.
- [ ] 3.2 Generate AI-enhanced whole-sheet previews for each non-mirror source sheet without creating partial sample strips.
- [ ] 3.3 Save accepted AI review candidates under `review/louis-hd/ai-preview/`.
- [ ] 3.4 Re-run any AI pass that drops frames, changes sheet layout, changes poses, or adds new visual elements.

## 4. Mirror Preview Derivation

- [ ] 4.1 Generate mirror preview outputs by horizontally flipping approved non-mirror AI previews.
- [ ] 4.2 Save mirror previews under `review/louis-hd/mirror-preview/`.
- [ ] 4.3 Update the manifest with mirror output paths and the non-mirror AI preview each mirror came from.

## 5. Manual Checks And Handoff

- [ ] 5.1 Manually check that every staged output is a whole sheet with the expected frame order and visible black background.
- [ ] 5.2 Manually check that `origin/` files remain unchanged and `build/sprite/sys/` has not been replaced by review outputs.
- [ ] 5.3 Provide the user with review paths and note that staged AI previews are not yet game-ready replacements.
- [ ] 5.4 Capture approval results separately before starting a later game-ready integration step.

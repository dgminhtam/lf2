## Context

WoodyEX is now a working duplicated character with separate readable dat files and a separate projectile object ID, but it still references original Woody bitmaps directly. The editable asset overlay workflow can copy selected assets from `origin/` into `decrypted/` and copy them into `build/`, so WoodyEX can now get its own visual asset folder without editing `origin/`.

LF2 uses mirror bitmap files such as `woody_0_mirror.bmp` when the character faces the opposite direction. A clean sprite split must copy and rename mirror pairs together with their normal sheets, even though the readable dat file normally references only the non-mirror sheet.

## Goals / Non-Goals

**Goals:**

- Give WoodyEX its own character-specific bitmap assets.
- Store WoodyEX-specific assets under a dedicated subfolder: `sprite/sys/woodyEX/`.
- Copy and rename all relevant normal/mirror sprite sheet pairs.
- Update WoodyEX dat references to point at the dedicated subfolder.
- Keep common/global assets such as shared sound effects unchanged.
- Add a reusable rule that future new-character assets should live in a dedicated subfolder and mirror files should be handled with their source sheets.

**Non-Goals:**

- Recolor, upscale, redraw, or otherwise visually change the copied images.
- Duplicate shared LF2 sound files.
- Change WoodyEX move data, balance, object IDs, or projectile behavior.
- Modify original Woody files or any file under `origin/`.
- Create a generic automated character duplicator in this change.

## Decisions

1. Use `sprite/sys/woodyEX/` as the dedicated asset folder.

   The copied files will be named after WoodyEX inside that folder, for example `sprite/sys/woodyEX/woodyEX_0.bmp`. This makes ownership obvious and keeps future character assets from crowding the flat `sprite/sys/` folder.

   Alternative considered: place `woodyEX_0.bmp` directly under `sprite/sys/`. Rejected because flat placement becomes hard to manage as more new characters are added.

2. Copy mirror files alongside normal sprite sheets.

   The split will include `woody_0_mirror.bmp`, `woody_1_mirror.bmp`, `woody_2_mirror.bmp`, and `woody_ball_mirror.bmp`, renamed into the WoodyEX subfolder. LF2 can use these mirror files when rendering left-facing sprites.

   Alternative considered: copy only files explicitly referenced in `.dat.txt`. Rejected because mirror files are implicit runtime companions and missing/old mirror files cause visual drift when the character faces left.

3. Keep face and small portrait in the same folder.

   `woody_f.bmp` and `woody_s.bmp` do not have mirror files, but they are still character-specific visuals. They should live with the other WoodyEX bitmaps.

   Alternative considered: leave face/small shared until visual editing starts. Rejected because the point of this change is to make WoodyEX visually independent before edits begin.

4. Keep sound files shared.

   The current sound references such as `data\003.wav`, `data\020.wav`, and similar remain global/common assets. They should not be duplicated until WoodyEX needs custom audio.

   Alternative considered: duplicate every referenced sound. Rejected because these are shared game sound effects and duplicating them adds clutter without current benefit.

## Risks / Trade-offs

- LF2 mirror naming expectations are path-sensitive -> Keep the `_mirror` suffix beside the renamed non-mirror file in the same folder.
- A dat reference may miss one copied asset -> Use `validate-assets --dat data/woodyEX.dat.txt --dat data/woodyEX_ball.dat.txt --build build` after build.
- Future agents may add assets flat under `sprite/sys/` again -> Update `AGENTS.md` and `docs/create-new-character.md` with the dedicated-folder and mirror-pair rule.
- Copied images look identical at first -> Accept; this change creates independent editable source, not visual differentiation.

## Migration Plan

1. Prepare/copy Woody bitmap assets from `origin/` into the editable overlay.
2. Move or copy them into `decrypted/sprite/sys/woodyEX/` with `woodyEX_*` names.
3. Update `decrypted/data/woodyEX.dat.txt` sprite references to `sprite\sys\woodyEX\...`.
4. Update `decrypted/data/woodyEX_ball.dat.txt` projectile bitmap reference to `sprite\sys\woodyEX\woodyEX_ball.bmp`.
5. Update project rules/docs for dedicated asset folders and mirror-pair handling.
6. Run the build workflow so assets and encrypted dat outputs are regenerated under `build/`.
7. Manually check asset resolution and confirm `origin/` remains unchanged.

## Open Questions

- Should future tooling auto-copy mirror files when a normal BMP is selected, or keep mirror selection explicit?
- Should the folder convention be `sprite/sys/<characterName>/` for all new characters, or should non-system character assets use a different top-level sprite folder?

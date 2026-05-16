## Context

The mod workflow now supports editable `decrypted/data/data.txt`, mod-created `.dat.txt` files, and encrypted build output generation. Woody currently uses character object `id: 10` and projectile object `id: 206`. The source data under `decrypted/` contains `woody.dat.txt` and `woody_ball.dat.txt`, and the editable manifest is prepared at `decrypted/data/data.txt`.

This change uses Woody as a baseline to create a separate playable character, Woody EX, while keeping all sprites and sounds shared with the original Woody for now.

## Goals / Non-Goals

**Goals:**

- Add Woody EX as a separate playable character entry.
- Add a separate Woody EX projectile data file and object ID so future projectile edits do not affect original Woody.
- Keep the first version visually identical to Woody except for the display name.
- Keep original Woody files unchanged.
- Build encrypted game-ready outputs under `build/`.

**Non-Goals:**

- Create new sprites, portraits, sounds, or UI assets.
- Change Woody EX balance, moves, input commands, hitboxes, or frame timings beyond projectile object references.
- Modify original `origin/` files.
- Remove or alter original Woody.

## Decisions

1. Use `id: 0` for Woody EX.

   LF2 still did not show Woody EX with `id: 12`, so this trial reuses the original template character slot `id: 0` and moves `template.dat` to `id: 12`. This checks whether the executable's character select is tied to specific built-in IDs.

   Alternative considered: use `id: 40` near the extended character range. Rejected after playtesting because Woody EX did not appear in the normal character select.

2. Use `id: 230` for Woody EX ball.

   Existing projectile/effect IDs use `200-229` with `227` unused but surrounded by existing entries. `230` is the next clean slot after the current projectile list and is easy to recognize.

   Alternative considered: use `227`. Rejected because `230` reads as an appended new projectile after the original list.

3. Duplicate both character and projectile data.

   Woody EX should not keep using `oid: 206` for Woody ball. The duplicated character will change its two `oid: 206` projectile spawns to `oid: 230`, and the duplicated projectile will change its self-spawn `oid: 206` to `oid: 230`.

   Alternative considered: share `woody_ball.dat` for the first version. Rejected because the purpose is to create a clean future mod target where projectile edits do not affect original Woody.

4. Reuse sprites and sounds for now.

   `woodyEX.dat.txt` and `woodyEX_ball.dat.txt` will continue referencing `sprite\sys\woody_*.bmp`, `sprite\sys\woody_f.bmp`, `sprite\sys\woody_s.bmp`, `sprite\sys\woody_ball.bmp`, and existing sound files. This gives a playable duplicate without a sprite scope expansion.

   Alternative considered: duplicate sprite files immediately. Rejected because the current goal is data duplication only.

5. Update only the editable manifest.

   Manifest entries are added to `decrypted/data/data.txt`. The build workflow will copy that manifest to `build/data/data.txt` during `encrypt-all`.

   Alternative considered: edit `build/data/data.txt` directly. Rejected because `build/` is disposable output.

## Risks / Trade-offs

- Character select ordering may still be constrained by LF2 executable behavior -> Use `id: 0` as a template-slot trial; if it still fails, investigate hard-coded select limits or unlock behavior.
- Woody EX looks identical to Woody -> Accept for the baseline; visual differentiation can be a later sprite/nameplate change.
- Missed projectile reference causes Woody EX to spawn original Woody ball -> Search duplicated files for `oid: 206` after editing and ensure only intended references remain.
- Shared sprites mean visual changes to source Woody sprites affect both characters -> Accept until a dedicated sprite duplication change is proposed.
- Build output may not include new files if workflow metadata is stale -> Use the mod build workflow, which discovers new `.dat.txt` files and marks them as mod-created.

## Migration Plan

1. Copy `decrypted/data/woody.dat.txt` to `decrypted/data/woodyEX.dat.txt`.
2. Copy `decrypted/data/woody_ball.dat.txt` to `decrypted/data/woodyEX_ball.dat.txt`.
3. Edit the duplicated character name and projectile object references.
4. Edit the duplicated projectile self-spawn object reference.
5. Add Woody EX and Woody EX ball entries to `decrypted/data/data.txt`.
6. Run the build workflow when requested so `build/` receives encrypted `.dat` files and the updated manifest.
7. Manually inspect changed lines and confirm original Woody/origin files were not modified.

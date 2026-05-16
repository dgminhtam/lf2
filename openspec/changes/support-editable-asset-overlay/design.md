## Context

The LF2 workspace has settled into three roles: `origin/` is immutable original game data, `decrypted/` is editable mod source, and `build/` is playable output. The current workflow already handles decrypted `.dat.txt`, mod-created `.dat.txt`, and managed plain files such as `data/data.txt`.

Sprite and audio assets are different from `.dat` files: they do not need LF2 dat decryption, but they still need a safe source/edit/build path. WoodyEX showed why this matters: the duplicated character can have separate `.dat` files while still sharing all of Woody's bitmap references. Future visual edits need copied asset files under the editable mod source, then matching references in `.dat.txt`, without touching `origin/`.

## Goals / Non-Goals

**Goals:**

- Treat selected LF2 assets as editable mod source files under `decrypted/`.
- Copy selected assets from `origin/` to `decrypted/` without overwriting existing edits unless explicitly requested.
- Copy asset overlays from `decrypted/` to `build/` during the build workflow.
- Resolve asset references using `decrypted/` first, then `origin/`, and report missing files clearly.
- Add manual checks suitable for sprite/image work: dimensions, format, and black color-key cleanliness for BMP sprites.
- Document the flow so future character duplication can include optional sprite separation.

**Non-Goals:**

- Modify WoodyEX or any other character assets in this change.
- Auto-generate new art, recolor sprites, upscale images, or create portraits.
- Parse LF2 frame data into a complete AST.
- Copy all original assets into `decrypted/` by default.
- Change encryption behavior for `.dat` files.
- Modify files under `origin/`.

## Decisions

1. Use `decrypted/` as an asset overlay, not a full mirror.

   Only selected editable assets should live under `decrypted/`, for example `decrypted/sprite/sys/woodyEX_0.bmp`. During build, these files overlay the existing full game asset tree under `build/`.

   Alternative considered: copy all assets from `origin/` into `decrypted/` during preparation. Rejected because it would bury the actual modded files inside a large copy of original assets.

2. Keep asset copying separate from dat encryption.

   `.dat.txt` files still go through LF2 text encoding and encryption. Assets such as `.bmp`, `.wav`, and `.wma` should be copied byte-for-byte.

   Alternative considered: treat all files under `decrypted/` as build inputs with one generic copy/encrypt pass. Rejected because encrypted dat files need metadata and error handling that does not apply to plain assets.

3. Extend source preparation with explicit asset selection.

   The workflow should support copying named relative paths from `origin/` to `decrypted/`, such as `sprite/sys/woody_0.bmp`. It may also support collecting references from a readable `.dat.txt` file, but the initial contract should stay explicit enough that the user knows which files become editable.

   Alternative considered: infer and copy every referenced asset from every `.dat.txt` file automatically. Rejected because many duplicated characters intentionally share most original assets at first.

4. Build should copy only supported asset overlay extensions.

   Start with LF2-relevant asset types: `.bmp`, `.wav`, `.wma`, and optionally `.png` for review or intermediate workflows only if the build already uses it. Avoid copying executables, recordings, or arbitrary files by default.

   Alternative considered: copy every non-`.dat.txt` file under `decrypted/`. Rejected because `decrypted/` contains metadata and other working files that are not game assets.

5. Manual checks should distinguish source availability from build availability.

   A readable `.dat.txt` reference is source-available if it exists in `decrypted/` or `origin/`, with `decrypted/` taking precedence. It is build-available if it exists under `build/` after the build workflow. Reports should show which layer satisfied each reference.

   Alternative considered: report only missing build files. Rejected because asset source mistakes are easier to fix before build output is inspected in game.

## Risks / Trade-offs

- Accidentally overwriting edited assets -> Default preparation skips files already present in `decrypted/`; require an explicit overwrite flag.
- Asset references use Windows backslashes -> Normalize paths with `pathlib.Path` while preserving LF2-compatible relative paths in `.dat.txt`.
- Build output becomes stale when an asset is edited -> Copy overlays during `encrypt-all` so dat and asset outputs update together.
- Sprite validation becomes too heavy -> Keep image checks targeted and manual: existence, dimensions, BMP format, and obvious color-key checks.
- Some assets are intentionally shared with originals -> Report shared/origin-resolved assets as informational, not errors.

## Migration Plan

1. Keep the existing `decrypted/` and `build/` trees.
2. Add supported asset extension discovery/copy helpers.
3. Extend source preparation to copy explicitly selected asset paths from `origin/` to `decrypted/`.
4. Extend build so supported asset overlays under `decrypted/` are copied to matching paths under `build/`.
5. Add manual check output that resolves asset references from readable `.dat.txt` files against `decrypted/`, `origin/`, and optionally `build/`.
6. Update the new-character guide with an optional "separate sprites" section.
7. Manually inspect with a small selected asset copy, without applying it to WoodyEX in this change.

## Open Questions

- Should the CLI expose asset preparation as `prepare-mod-source --asset <path>` or as a dedicated `prepare-assets` subcommand?
- Should `.png` be considered buildable output, or remain only for review/intermediate workflows?
- Should mirror BMP files be copied automatically when their non-mirror source is selected?
- Should asset reference checks parse audio references in addition to sprite references in the first implementation?

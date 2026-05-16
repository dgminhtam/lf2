## Context

The LF2 workspace now has three intended roles: `origin/` is the immutable original game, `decrypted/` is the editable mod source, and `build/` is the game-ready output tree. The existing dat workflow can decrypt and re-encrypt the original `.dat` set, but real modding requires two additional behaviors:

- editable plain config files such as `data/data.txt` must have a source-of-truth location outside `origin/` and `build/`
- newly duplicated `.dat.txt` files, such as a future `woodyEX.dat.txt`, must be included in build output even though they were not present in the original decrypt metadata

Without these behaviors, a duplicated character can be edited in `decrypted/` but still fail to appear in game because `data.txt` is not managed or because `encrypt-all` ignores new readable files.

## Goals / Non-Goals

**Goals:**

- Treat `decrypted/` as the editable source for modded LF2 data.
- Include selected plain text game files, starting with `data/data.txt`, in the editable source and build workflows.
- Encrypt both original and newly added `.dat.txt` files from `decrypted/` into matching `.dat` files under `build/`.
- Preserve safe round-trip behavior for original files that already have decrypt metadata.
- Provide manual check reporting for manifest references, duplicate IDs, missing readable files, missing build outputs, and unknown/unbuildable `.dat.txt` files.
- Keep `origin/` unchanged.

**Non-Goals:**

- Duplicate Woody or implement any specific character mod.
- Parse LF2 frame data into a structured AST.
- Modify sprites, audio, recordings, or executables.
- Replace manual text editing with a GUI.
- Guarantee gameplay balance or correctness of modded character data.

## Decisions

1. Make `decrypted/` the source of truth for mod text.

   `data/data.txt` should be copied from `origin/` into `decrypted/` during the source preparation workflow, then copied from `decrypted/` to `build/` during build. This avoids editing `origin/` and avoids treating `build/` as source.

   Alternative considered: continue editing `build/data/data.txt` manually. Rejected because `build/` is disposable output and manual edits are easy to lose.

2. Support new `.dat.txt` files by deriving build records.

   For original files, build should use recorded metadata exactly as today. For new readable files that are not present in metadata, build should derive a relative `.dat` path from the `.dat.txt` name and use standard LF2 v2.x prefix behavior unless explicit metadata is provided.

   Alternative considered: require users to hand-edit `.lf2_dat_metadata.json`. Rejected because metadata is an implementation detail and manual edits are fragile.

3. Keep metadata explicit but regeneratable.

   The workflow should be able to update metadata for new files without losing metadata for original files. New file metadata should record that the source is mod-created rather than origin-backed, and manual check reporting should identify files whose metadata cannot support encryption.

   Alternative considered: ignore metadata for all new files and hard-code prefix reconstruction only. Rejected because later tooling needs to distinguish original files from mod-created files.

4. Inspect the manifest from editable source.

   Once `decrypted/data/data.txt` exists, manual manifest checks should prefer it over `origin/data/data.txt` for mod workflows. They should report duplicate object/background IDs, referenced `.dat` files without readable source, and readable `.dat.txt` files that are not referenced when that is likely accidental.

   Alternative considered: inspect only `origin/data/data.txt`. Rejected because new modded objects are intentionally absent from the original manifest.

5. Keep commands small and predictable.

   The CLI can add commands or options such as `prepare-mod-source`, `build-mod`, or extend existing behavior. The important contract is that the user has a repeatable path from editable source to game-ready build output, with command-based checks left as user-directed utilities.

   Alternative considered: create one monolithic mod command. Deferred because the existing CLI is already understandable and small commands are easier to inspect manually.

## Risks / Trade-offs

- New file prefix assumptions are wrong -> Default to the known LF2 v2.x prefix behavior, expose metadata, and make manual check reporting show a clear message if a file cannot be built safely.
- Manifest manual checks become too strict during experiments -> Distinguish errors that break build from warnings that indicate likely unused files.
- Duplicate IDs are allowed accidentally -> Parse `data/data.txt` and report duplicate IDs inside each manifest section before build is trusted.
- Existing byte comparison becomes noisy after intentional mods -> Keep byte comparison as an optional user-directed utility, and add mod-build manual checks that inspect output existence instead of byte equality.
- Plain text files beyond `data/data.txt` may matter later -> Start with `data/data.txt` and keep the copy/include list extensible.

## Migration Plan

1. Preserve the existing full decrypt result under `decrypted/`.
2. Add source preparation for `data/data.txt` so the editable manifest lives under `decrypted/data/data.txt`.
3. Extend build logic to copy managed plain files from `decrypted/` to `build/`.
4. Extend build logic to discover `.dat.txt` files under `decrypted/` and build both metadata-backed and mod-created files.
5. Add manual check reporting for manifest IDs, manifest references, buildable readable files, and output existence.
6. Manually inspect that a synthetic duplicated `.dat.txt` source can build without touching `origin/` when the user requests that workflow.

## Open Questions

- Should the command name be a new mod-specific command such as `build-mod`, or should existing `encrypt-all` grow this behavior by default?
- Should unreferenced `.dat.txt` files be warnings or errors?
- Which plain files beyond `data/data.txt`, if any, should be managed in the first implementation?

## Why

The current decrypt/build workflow can round-trip original LF2 `.dat` files, but it is still awkward for real modding because new mod-created `.dat.txt` files and plain manifest files such as `data/data.txt` are not first-class editable sources under `decrypted/`. This blocks safe character duplication workflows like creating a separate Woody EX without manually patching generated build output.

## What Changes

- Add a mod-friendly source layout where selected plain game config files, especially `data/data.txt`, can be edited under `decrypted/` and copied into `build/`.
- Extend build behavior so newly added readable `.dat.txt` files under `decrypted/` can be encrypted into matching `.dat` files under `build/`.
- Provide a safe metadata strategy for new `.dat.txt` files that did not exist in `origin/`, using standard LF2 prefix handling or explicit metadata generation.
- Add manual check reporting for manifest references missing from `decrypted/`, missing build outputs, duplicate IDs, and `.dat.txt` files that are not buildable.
- Keep `origin/` immutable and keep `build/` as disposable game-ready output.
- Do not implement any specific character mod such as Woody EX in this change.

## Capabilities

### New Capabilities
- `lf2-mod-build-workflow`: Covers editable mod source files under `decrypted/`, build output generation for both original and newly added `.dat.txt` files, manifest synchronization, and manual checks needed before adding duplicated characters.

### Modified Capabilities
- None.

## Impact

- Affected tooling: `tools/lf2_dat.py` and possibly the compatibility wrapper `decrypt.py`.
- Affected data workflow: `decrypted/` becomes the editable source for modded `.dat.txt` files and selected plain config files; `build/` receives encrypted `.dat` outputs and copied plain config outputs.
- Affected manual checks: manifest and ID inspection becomes clearer so character duplication issues can be caught before playtesting.
- No changes to original game files under `origin/`.

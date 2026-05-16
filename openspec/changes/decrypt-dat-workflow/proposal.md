## Why

LF2 `.dat` files are currently encrypted/obfuscated, which makes it hard to inspect, modify, review, or build tooling around character, weapon, effect, stage, and background data. A repeatable decrypt/encrypt workflow is needed before coding higher-level editors or game-data changes.

## What Changes

- Add a safe workflow for decrypting every LF2 `.dat` file from `origin/` into a separate readable workspace.
- Preserve original files under `origin/` as immutable source data.
- Add a build path that encrypts edited readable data back into game-ready `.dat` files under a separate output directory.
- Preserve relative paths so `origin/data/woody.dat` maps predictably to readable and build outputs.
- Add manual check reporting so malformed, missing, or suspicious decrypt outputs are visible before implementation work depends on them.
- Document the LF2 key, header handling, encoding assumptions, and manual check steps.

## Capabilities

### New Capabilities

- `lf2-dat-workflow`: Decrypt, inspect, edit, manually check, and re-encrypt LF2 `.dat` files without overwriting the original game assets.

### Modified Capabilities

- None.

## Impact

- Affected scripts: `decrypt.py` will likely be replaced or refactored into reusable tooling.
- Affected data layout: add generated/readable output folders such as `decrypted/` and `build/`.
- Affected docs: update `AGENTS.md` and any workflow notes to reflect `origin/` as the immutable source.
- No runtime game files in `origin/` should be modified by this change.

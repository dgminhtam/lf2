## Why

Louis and LouisEX sprites should be enhanced as whole sprite sheets, but AI-enhanced art needs visual approval before it is trusted as game-ready data. A dedicated review folder lets the project generate HD preview assets without touching `origin/` or replacing playable assets too early.

## What Changes

- Add a Louis sprite HD review workflow that writes enhanced previews into a dedicated project folder for manual approval.
- Include Louis, LouisEX, and their related armor object sprites in the review scope.
- Preserve original files under `origin/` and avoid changing `build/` until approved.
- Generate mirror outputs from approved non-mirror sheets by horizontal flip instead of asking AI to redraw mirror sheets separately.
- Treat AI output as review preview first; game-ready normalization and integration happen only after approval.

## Capabilities

### New Capabilities
- `sprite-hd-review-staging`: Defines how HD sprite enhancement outputs are staged for review before game integration.

### Modified Capabilities

## Impact

- Affected assets: Louis, LouisEX, and Louis armor BMP sprites under `origin/sprite/sys/`.
- Affected data references: `origin/data/louis.dat`, `origin/data/louisEX.dat`, `origin/data/weapon10.dat`, and `origin/data/weapon11.dat` are used for metadata inspection only.
- New output area: a review/staging folder under the project tree, separate from `origin/` and `build/`.
- No breaking changes to the LF2 DAT codec, decrypted data workflow, or current playable build.

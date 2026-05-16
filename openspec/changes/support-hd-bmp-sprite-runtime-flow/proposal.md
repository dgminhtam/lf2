## Why

The direct PNG runtime spike for WoodyEX did not appear to work in LF2, so the HD sprite workflow needs a clear game-ready fallback that keeps PNG as review/source and converts to BMP for runtime testing. Locking this flow now prevents future sprite work from repeating the same PNG experiment and gives WoodyEX a practical path to test the 2x HD sheet in-game.

## What Changes

- Treat HD PNG sheets as editable/review source assets, not direct LF2 runtime assets.
- Add a BMP runtime flow for `woodyEX_0_hd_sheet_ai_1600x1120.png`.
- Convert the HD PNG sheet and its mirror into BMP files under the WoodyEX editable asset folder.
- Update WoodyEX `file(0-69)` to reference the HD BMP with `w: 158 h: 158 row: 10 col: 7`.
- Build and copy the full WoodyEX asset set so LF2 can test the BMP path without missing files.
- Record the manual LF2 result and whether 24-bit BMP is enough or an 8-bit indexed BMP fallback is needed.

## Capabilities

### New Capabilities
- `hd-bmp-sprite-runtime-flow`: Defines the practical LF2 runtime flow for using HD sprite sheets through BMP output after PNG review/enhancement.

### Modified Capabilities
- None.

## Impact

- Affects `decrypted/data/woodyEX.dat.txt` during implementation.
- Adds new BMP outputs beside the existing WoodyEX PNG/BMP assets under `decrypted/sprite/sys/woodyEX/`.
- Copies the new BMP and mirror BMP into `build/sprite/sys/woodyEX/`.
- Uses the existing `encrypt-all` build flow; automated tests and broad validation remain out of scope unless explicitly requested.
- May reveal that LF2 requires 8-bit indexed BMPs instead of 24-bit BMPs; if so, the conversion step should be adjusted rather than reverting to PNG runtime references.

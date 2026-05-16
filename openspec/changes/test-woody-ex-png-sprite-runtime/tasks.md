## 1. Prepare PNG Runtime Reference

- [x] 1.1 Confirm `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png` exists and is `1600x1120`.
- [x] 1.2 Update `decrypted/data/woodyEX.dat.txt` `file(0-69)` to reference `sprite\sys\woodyEX\woodyEX_0_hd_sheet_ai_1600x1120.png` with `w: 158 h: 158 row: 10 col: 7`.

## 2. Build Test Assets

- [x] 2.1 Run the normal build step needed to regenerate `build/data/woodyEX.dat`.
- [x] 2.2 Copy `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png` into `build/sprite/sys/woodyEX/`.
- [x] 2.3 Confirm the PNG exists in `build/sprite/sys/woodyEX/` and the original WoodyEX BMP assets remain available.

## 3. Manual Runtime Check

- [x] 3.1 Open LF2 from `build/` and select WoodyEX.
- [x] 3.2 Check whether frames from `woodyEX_0` render from the PNG sheet or fail to load.
- [x] 3.3 Record the result as PNG supported, PNG unsupported, or inconclusive.
- [ ] 3.4 If the test fails or after the spike is complete, restore `file(0-69)` to `sprite\sys\woodyEX\woodyEX_0.bmp  w: 79  h: 79  row: 10  col: 7` unless the user explicitly wants to keep the PNG reference.

## 1. Close PNG Runtime Assumption

- [x] 1.1 Record the result of `test-woody-ex-png-sprite-runtime` as PNG unsupported or not working in the manual runtime check.
- [x] 1.2 Confirm the HD source PNG `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.png` exists and remains unchanged as the review/source asset.

## 2. Create HD BMP Runtime Assets

- [x] 2.1 Convert `woodyEX_0_hd_sheet_ai_1600x1120.png` to `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.bmp` as the first 24-bit BMP runtime candidate.
- [x] 2.2 Create `decrypted/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120_mirror.bmp` from the HD BMP or PNG source.
- [x] 2.3 Confirm both HD BMP files are `1600x1120` and preserve the black background.

## 3. Wire WoodyEX to HD BMP

- [x] 3.1 Update `decrypted/data/woodyEX.dat.txt` `file(0-69)` to reference `sprite\sys\woodyEX\woodyEX_0_hd_sheet_ai_1600x1120.bmp` with `w: 158 h: 158 row: 10 col: 7`.
- [x] 3.2 Keep the original `sprite\sys\woodyEX\woodyEX_0.bmp  w: 79 h: 79 row: 10 col: 7` rollback value documented in the change.

## 4. Build BMP Runtime Test

- [x] 4.1 Run `py tools\lf2_dat.py encrypt-all` to regenerate `build/data/woodyEX.dat`.
- [x] 4.2 Copy the full WoodyEX asset folder from `decrypted/sprite/sys/woodyEX/` to `build/sprite/sys/woodyEX/` so BMP, mirror BMP, PNG source, and original BMP files are available.
- [x] 4.3 Confirm `build/sprite/sys/woodyEX/woodyEX_0_hd_sheet_ai_1600x1120.bmp` and `_mirror.bmp` exist.

## 5. Manual Runtime Check

- [ ] 5.1 Open LF2 from `build/` and select WoodyEX.
- [ ] 5.2 Check whether frames from `woodyEX_0` render using the HD BMP sheet.
- [ ] 5.3 Record the result as 24-bit BMP supported, 24-bit BMP unsupported, or inconclusive.
- [ ] 5.4 If 24-bit BMP fails, create an 8-bit indexed BMP fallback task/change before continuing full HD sprite work.

## 1. Asset Inventory

- [x] 1.1 Confirm WoodyEX currently references Woody bitmap assets in `decrypted/data/woodyEX.dat.txt` and `decrypted/data/woodyEX_ball.dat.txt`.
- [x] 1.2 Confirm all required original Woody normal and mirror bitmap sources exist under `origin/sprite/sys/`.
- [x] 1.3 Confirm common sound references should remain shared and are not part of this asset split.

## 2. Dedicated Asset Folder

- [x] 2.1 Create or populate `decrypted/sprite/sys/woodyEX/` with copied Woody character sheet assets renamed to `woodyEX_0.bmp`, `woodyEX_1.bmp`, and `woodyEX_2.bmp`.
- [x] 2.2 Copy and rename character sheet mirror assets to `woodyEX_0_mirror.bmp`, `woodyEX_1_mirror.bmp`, and `woodyEX_2_mirror.bmp`.
- [x] 2.3 Copy and rename face and small portrait assets to `woodyEX_f.bmp` and `woodyEX_s.bmp`.
- [x] 2.4 Copy and rename projectile assets to `woodyEX_ball.bmp` and `woodyEX_ball_mirror.bmp`.

## 3. Dat Reference Updates

- [x] 3.1 Update `decrypted/data/woodyEX.dat.txt` `head:` and `small:` references to `sprite\sys\woodyEX\...`.
- [x] 3.2 Update `decrypted/data/woodyEX.dat.txt` character `file(...)` sprite sheet references to `sprite\sys\woodyEX\woodyEX_*.bmp`.
- [x] 3.3 Update `decrypted/data/woodyEX_ball.dat.txt` projectile bitmap reference to `sprite\sys\woodyEX\woodyEX_ball.bmp`.
- [x] 3.4 Confirm WoodyEX sound references still point to shared `data\*.wav` assets.

## 4. Rules And Documentation

- [x] 4.1 Update `AGENTS.md` with the rule that new character-specific assets should live under a dedicated folder such as `sprite/sys/<characterName>/`.
- [x] 4.2 Update `AGENTS.md` with the rule that `_mirror.bmp` files are required companions when splitting sprite sheets that have mirror files.
- [x] 4.3 Update `docs/create-new-character.md` to show the dedicated-folder convention for new character assets.
- [x] 4.4 Update `docs/create-new-character.md` to explain mirror file importance for left-facing character rendering.

## 5. Build And Manual Checks

- [x] 5.1 Run the build workflow so WoodyEX dedicated assets are copied into `build/` and WoodyEX dat files are re-encrypted.
- [x] 5.2 Run targeted asset validation for `woodyEX.dat.txt` and `woodyEX_ball.dat.txt`.
- [x] 5.3 Confirm validation reports WoodyEX bitmap references resolving from `decrypted/` with matching build outputs.
- [x] 5.4 Confirm original Woody assets under `origin/sprite/sys/woody*.bmp` were not modified.

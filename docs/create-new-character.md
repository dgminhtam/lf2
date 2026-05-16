# LF2 New Character Guide

This guide records the working workflow used for duplicating Woody into `WoodyEX`.
Use it as a checklist when creating another character so the same mistakes do not repeat.

## Folder Roles

- `origin/`: original LF2 files. Do not edit this folder for mods.
- `decrypted/`: editable mod source. Change `.dat.txt` files here.
- `build/`: generated game-ready output. Rebuild this folder from `decrypted/`.

The usual direction is:

```text
origin -> decrypted -> build -> run LF2 from build
```

Do not edit `build/data/*.dat` directly. Those files are encrypted output and will be overwritten by the build workflow.

## Character Duplication Checklist

### 1. Copy the readable source files

For a Woody-style duplicate:

```text
decrypted/data/woody.dat.txt      -> decrypted/data/woodyEX.dat.txt
decrypted/data/woody_ball.dat.txt -> decrypted/data/woodyEX_ball.dat.txt
```

Keep the original files unchanged:

```text
decrypted/data/woody.dat.txt
decrypted/data/woody_ball.dat.txt
origin/**
```

### 2. Change the character display name

In the duplicated character file:

```text
<bmp_begin>
name: WoodyEX
```

Avoid spaces in the LF2 `name:` value. `name: Woody EX` may appear in-game as only `Woody` because the engine can treat the space as a separator.

Use compact names such as:

```text
WoodyEX
DeepEX
Davis2
```

### 3. Give projectiles their own object ID

If the character creates a projectile, duplicate that projectile file too.

For WoodyEX:

```text
decrypted/data/woodyEX.dat.txt
decrypted/data/woodyEX_ball.dat.txt
```

Change character projectile spawns from the original projectile ID to the new one:

```text
oid: 206 -> oid: 230
```

Also change self-spawns inside the duplicated projectile file if they exist:

```text
decrypted/data/woodyEX_ball.dat.txt
oid: 206 -> oid: 230
```

After editing, search the duplicated files:

```powershell
Select-String -Path decrypted\data\woodyEX*.dat.txt -Pattern 'oid: 206|oid: 230'
```

For WoodyEX, `woodyEX.dat.txt` should use `oid: 230` for Woody ball spawns.

### 4. Optional: separate sprite assets

By default, a duplicated character can share the original character sprites. That is enough to test dat duplication, but any visual edits would affect every character that points to the same bitmap.

When you want a new character to have editable images, put those images in a dedicated subfolder such as:

```text
decrypted/sprite/sys/woodyEX/
```

Prepare separate asset copies under `decrypted/`:

```powershell
py tools\lf2_dat.py prepare-assets sprite/sys/woody_0.bmp sprite/sys/woody_0_mirror.bmp sprite/sys/woody_1.bmp sprite/sys/woody_1_mirror.bmp sprite/sys/woody_2.bmp sprite/sys/woody_2_mirror.bmp sprite/sys/woody_f.bmp sprite/sys/woody_s.bmp sprite/sys/woody_ball.bmp sprite/sys/woody_ball_mirror.bmp
```

Then copy or move the prepared files into the character subfolder using the new character naming scheme, for example:

```text
decrypted/sprite/sys/woodyEX/woodyEX_0.bmp
decrypted/sprite/sys/woodyEX/woodyEX_0_mirror.bmp
decrypted/sprite/sys/woodyEX/woodyEX_1.bmp
decrypted/sprite/sys/woodyEX/woodyEX_1_mirror.bmp
decrypted/sprite/sys/woodyEX/woodyEX_2.bmp
decrypted/sprite/sys/woodyEX/woodyEX_2_mirror.bmp
decrypted/sprite/sys/woodyEX/woodyEX_f.bmp
decrypted/sprite/sys/woodyEX/woodyEX_s.bmp
decrypted/sprite/sys/woodyEX/woodyEX_ball.bmp
decrypted/sprite/sys/woodyEX/woodyEX_ball_mirror.bmp
```

The `_mirror.bmp` files matter: LF2 uses them when a character or projectile faces left, so split them together with the normal sheets.

After the files are copied and renamed, update the duplicated dat files:

```text
head: sprite\sys\woodyEX\woodyEX_f.bmp
small: sprite\sys\woodyEX\woodyEX_s.bmp
file(0-69): sprite\sys\woodyEX\woodyEX_0.bmp
file(70-139): sprite\sys\woodyEX\woodyEX_1.bmp
file(140-209): sprite\sys\woodyEX\woodyEX_2.bmp
```

And in the duplicated projectile dat:

```text
file(0-11): sprite\sys\woodyEX\woodyEX_ball.bmp
```

The asset overlay flow only prepares and builds editable assets. It does not automatically apply new sprite names to WoodyEX or any other character.

During build, supported assets under `decrypted/` are copied into matching paths under `build/`:

```powershell
py tools\lf2_dat.py encrypt-all
```

Use the asset check when you want to confirm references:

```powershell
py tools\lf2_dat.py validate-assets --dat data/woodyEX.dat.txt --build build
```

### 5. Register the files in the editable manifest

Edit only:

```text
decrypted/data/data.txt
```

Add or update object entries in the `<object>` section.

Current working WoodyEX trial:

```text
id: 12  type: 0  file: data\template.dat
id: 10  type: 0  file: data\woody.dat
id:  0  type: 0  file: data\woodyEX.dat

id: 206  type: 3  file: data\woody_ball.dat
id: 230  type: 3  file: data\woodyEX_ball.dat
```

Notes:

- `type: 0` is a character object.
- `type: 3` is commonly used for projectile/effect objects.
- Keep object IDs unique inside the object list.
- Background IDs in the background section are separate and can repeat numbers used by object IDs.

### 6. Be careful with character IDs and visibility

LF2 may not show every new `type: 0` object ID in the normal character select.

If a new character does not seem to appear:

1. First check the name. It may be visible but still called the old name.
2. Use a no-space `name:` such as `WoodyEX`.
3. Try a known visible slot, such as the template slot `id: 0`, to prove the character data works.
4. Move the original `template.dat` to another free character ID if needed.

Do not assume the data failed just because the select screen still shows the old name.

## Build

After changing files under `decrypted/`, rebuild:

```powershell
py tools\lf2_dat.py encrypt-all
```

Expected successful output shape:

```json
{
  "failures": 0,
  "processed": 81,
  "success": 81
}
```

Then run LF2 from:

```text
build/lf2.exe
```

## Manual Verification

Check the editable source:

```powershell
Select-String -Path decrypted\data\data.txt,decrypted\data\woodyEX.dat.txt -Pattern 'woodyEX|woodyEX_ball|^name:|oid: 230'
```

Check the generated manifest:

```powershell
Select-String -Path build\data\data.txt -Pattern 'template\.dat|woody\.dat|woodyEX|woodyEX_ball'
```

Check the encrypted build output by decrypting the first bytes in memory:

```powershell
py -c "from pathlib import Path; from tools.lf2_dat import decrypt_bytes, STANDARD_PREFIX_LENGTH; plain=decrypt_bytes(Path('build/data/woodyEX.dat').read_bytes())[STANDARD_PREFIX_LENGTH:]; print(plain[:120].decode('big5', errors='replace'))"
```

The output should include:

```text
<bmp_begin>
name: WoodyEX
```

## Debug Flow

Use this order when something looks wrong:

```text
Does build/data/data.txt contain the new entry?
        |
        v
Does build/data/<new>.dat decrypt to the expected name?
        |
        v
Is the name written without spaces?
        |
        v
Is the character using a visible character slot?
        |
        v
Do projectile oid references point to the duplicated projectile?
```

## WoodyEX Lessons Learned

- `name: Woody EX` can still look like `Woody` in-game. Use `name: WoodyEX`.
- A character can be present even when it looks identical to the original.
- Build output must be regenerated after every `decrypted/` edit.
- Manifest edits belong in `decrypted/data/data.txt`, not only in `build/data/data.txt`.
- Duplicating a character without duplicating projectile objects makes future projectile changes affect the original character.
- Testing with the template slot is useful to separate "data did not load" from "character select did not show this ID".

## Context

The workspace contains an LF2 data set under `origin/`. The encrypted game data is spread across `origin/data/*.dat` and `origin/bg/**/*.dat`, while `origin/data/data.txt` acts as the manifest for game objects and backgrounds. Existing ad hoc decryption targets a single file and assumes a `data/` folder at the workspace root, which no longer matches the project layout.

LF2 `.dat` files use the key `SiuHungIsAGoodBearBecauseHeIsVeryGood`. Decryption subtracts the repeating key byte from each encrypted byte. Most readable LF2 data starts after a 123-byte encrypted header/prefix; character and object files commonly begin with `<bmp_begin>` after that prefix, while background files begin with plain fields such as `name:` after the same offset.

## Goals / Non-Goals

**Goals:**

- Provide reusable tooling for decrypting all LF2 `.dat` files from `origin/`.
- Preserve relative paths between source, readable output, and encrypted build output.
- Keep `origin/` immutable and never overwrite original assets during normal workflows.
- Produce readable text outputs suitable for inspection, editing, diffing, and future code tooling.
- Re-encrypt edited readable files into a separate game-ready output tree.
- Report file counts, failures, suspicious marker/header issues, and changed outputs.

**Non-Goals:**

- Build a graphical editor.
- Parse every LF2 frame/body/attack field into a structured AST.
- Modify sprites, audio, recordings, or executable files.
- Guarantee game balance or gameplay correctness after manual edits.

## Decisions

1. Use separate directory roles.

   - `origin/` remains the immutable source of original game files.
   - `decrypted/` stores readable text files preserving relative paths.
   - `build/` stores encrypted `.dat` files generated from `decrypted/`.

   Alternative considered: decrypt in place beside each original file. Rejected because it increases the chance of overwriting original game data and makes generated files harder to clean.

2. Preserve relative paths and extensions intentionally.

   Decrypting `origin/data/woody.dat` should produce a predictable readable path such as `decrypted/data/woody.dat.txt`, while encryption should write `build/data/woody.dat`. This keeps source identity clear while allowing text editors to recognize readable outputs.

   Alternative considered: replace `.dat` with `.txt`. Rejected because it loses the original target extension in bulk workflows.

3. Treat the 123-byte prefix as metadata needed for round trips.

   Readable text output should omit the encrypted prefix for editing, but the workflow must retain enough metadata to rebuild valid encrypted `.dat` files. Metadata can be stored in a manifest/report file keyed by relative path, including prefix length and source hash.

   Alternative considered: hard-code prefix length only. This is acceptable for known LF2 v2.x files but weaker for manual inspection and future variants.

4. Keep encoding explicit.

   Decode readable LF2 text using `big5` with replacement for inspection. Write edited text as UTF-8 only for working files, then encode back to the expected LF2-compatible byte encoding during build. The build step should fail or warn when characters cannot be represented safely.

   Alternative considered: keep decrypted files as raw bytes only. Rejected because the goal is code/editability, but a binary-preserving mode can still be useful for diagnostics.

5. Prefer a small CLI module over one-off scripts.

   Refactor `decrypt.py` into reusable tooling with commands for `decrypt-all` and `encrypt-all`; any compare or report command remains a user-directed utility rather than a default agent step. The tooling should avoid external dependencies unless a clear need appears.

   Alternative considered: keep extending `decrypt.py`. Rejected because single-file hard-coded scripts will become brittle once multiple directories and round trips are required.

## Risks / Trade-offs

- Header handling is wrong for a file variant -> Inspect marker/prefix detection per file and record prefix length in a report.
- Text encoding loses characters during round trip -> Build step must detect replacement/unencodable characters and report the affected file.
- Generated outputs accidentally get treated as source -> Document directory roles and keep generated folders separate from `origin/`.
- Re-encrypted output does not match original for unchanged files -> Keep byte comparison as an optional user-directed utility for unchanged content.
- Manual edits produce syntactically invalid LF2 data -> Add lightweight manual checks for expected markers and manifest-referenced files before build output is trusted.

## Migration Plan

1. Create or refactor tooling around a reusable LF2 dat codec module.
2. Generate `decrypted/` from `origin/` without modifying any original files.
3. Manually inspect counts and sample outputs for character, weapon, projectile, stage, and background files.
4. Add build output generation under `build/`.
5. Keep optional byte comparison available for unchanged decrypted files when the user requests it.
6. Update `AGENTS.md` with the finalized workflow.

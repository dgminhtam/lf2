## 1. Update Skill Documentation

- [ ] 1.1 Add a masked per-cell AI enhancement section to `.codex/skills/enhance-sprite-hd/SKILL.md`.
- [ ] 1.2 Document that masked per-cell AI is optional and deterministic cleanup remains the default.
- [ ] 1.3 Document the exact flow: split cells, create mask, lock canvas, AI inside mask, preserve silhouette, compare output, reject unsafe frames, rebuild sheet.
- [ ] 1.4 Add a masked-cell prompt template that forbids silhouette, pose, canvas, and out-of-mask changes.
- [ ] 1.5 Add accept/reject criteria for canvas size, bbox drift, silhouette area delta, out-of-mask pixels, and frame-layout preservation.

## 2. Add Masked AI Helper Scripts

- [ ] 2.1 Add `scripts/split_lf2_sheet_cells.ps1` to extract fixed cells from a sheet using `w`, `h`, `row`, `col`, and frame range metadata.
- [ ] 2.2 Add `scripts/create_lf2_cell_mask.ps1` to create subject masks from alpha or LF2 black/near-black background.
- [ ] 2.3 Add `scripts/compare_lf2_cell_output.ps1` to compare source and generated cells for canvas size, bbox drift, silhouette area delta, and out-of-mask pixels.
- [ ] 2.4 Add `scripts/rebuild_lf2_sheet_from_cells.ps1` to rebuild the full sheet from accepted cells and source fallbacks.
- [ ] 2.5 Ensure helper scripts output JSON summaries suitable for quick inspection.

## 3. Validation And Safety

- [ ] 3.1 Run PowerShell parser checks for new scripts.
- [ ] 3.2 Run a targeted script smoke check on a copied sheet/cell under `build/tmp/`, not on production assets.
- [ ] 3.3 Confirm the change does not modify `origin/`, DAT files, or build runtime assets.

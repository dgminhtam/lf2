## Context

The current `enhance-sprite-hd` skill now has a safer deterministic LF2 flow, but some cases may still benefit from AI detail enhancement. Whole-sheet AI output is too risky for production LF2 sprites because it can shift frames, change silhouettes, and introduce extra details outside a frame.

The safer AI approach is to treat AI as a constrained per-cell retouch step. The sheet is split into fixed cells, each cell gets a subject mask from the existing sprite silhouette, AI can only enhance inside that mask, and each output is compared against the source before it can be rebuilt into the sheet.

## Goals / Non-Goals

**Goals:**
- Document a cautious optional AI lane inside `enhance-sprite-hd`.
- Split LF2 sheets into fixed cells based on DAT metadata.
- Generate per-cell masks from the existing alpha/color-key silhouette.
- Lock AI input and output to the exact cell canvas size.
- Restrict AI changes to the masked subject area with a small optional mask expansion.
- Compare generated cells against source cells and reject unsafe outputs.
- Rebuild the sheet only from accepted cells.
- Continue using the existing LF2 runtime export path after sheet reconstruction.

**Non-Goals:**
- Do not make AI the default enhancement path.
- Do not enhance any actual character asset in this change.
- Do not build a complete visual diff UI.
- Do not allow AI to redesign characters, poses, effects, or animation timing.
- Do not change DAT frame coordinates, hitboxes, or gameplay data.

## Decisions

- AI enhancement is cell-based, not whole-sheet-based.
  - Rationale: A single bad whole-sheet generation can corrupt many frames; cell-level validation localizes risk.
  - Alternative considered: Continue full-sheet prompts with stricter text. Prior results still changed canvas size and introduced small visual errors.

- The mask comes from the existing sprite silhouette.
  - Rationale: The source silhouette defines what pixels AI may touch.
  - Alternative considered: Let AI decide the subject region. That weakens the safety guarantee.

- A small mask dilation is allowed.
  - Rationale: Edge cleanup needs a little room around the existing silhouette.
  - Alternative considered: Strict mask only. That can prevent edge cleanup and hair detail repair.

- Acceptance is metric-based before visual review.
  - Rationale: Automated checks catch obvious failures like wrong canvas, out-of-mask pixels, large bounding-box changes, or silhouette drift.
  - Alternative considered: Visual review only. That is slower and easier to miss frame-specific mistakes.

- Rejected frames fall back to source or require retry.
  - Rationale: A bad AI frame must never silently enter the rebuilt sheet.
  - Alternative considered: Keep the generated frame and clean later. That makes animation artifacts hard to track.

## Risks / Trade-offs

- Metrics may reject useful improvements -> Allow thresholds to be configurable and report why each frame was rejected.
- Metrics may accept subtle semantic changes -> Keep final visual review of accepted frames/sheet.
- Splitting and rebuilding can introduce alignment errors -> Derive cell coordinates from DAT metadata and validate reconstructed dimensions.
- AI may still alter the subject inside mask -> Prompt must forbid silhouette/pose changes, and comparison should include bbox and alpha-area deltas.
- The workflow is more complex than deterministic cleanup -> Keep it optional and documented as an advanced lane.

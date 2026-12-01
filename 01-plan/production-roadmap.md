# Production Roadmap: chunk by chunk

> **Series update (2026-11-11):** each chunk below is now its own EPISODE (Ep0 intro + one video per rule, posted in order). See PROJECT.md "SERIES PLAN". R9 is built first, published after R1–R8.

**Workflow (user decision 2026-11-11):** build, render and approve one chunk at a time. Recording scripts can be prepped ahead,
but each chunk is optimized and locked before moving on. A locked chunk is never re-rendered unless its script changes.

## Per-chunk pipeline
1. **Script:** narration lines for the chunk (v2, 10 Rules), lint passes (claims + numbers).
2. **Temp voice:** Piper lines for the chunk → chunk timeline (sets every duration).
3. **Assets:**
   - IDE: Playwright recorder for the chunk (`04-visuals/ide/record_<chunk>.py`) → raw recording + cell/line coordinates.
   - Animation: Remotion scene for the chunk (alive.ts: slow, flowing; continuous breathing).
4. **Assemble** (Remotion): animation + IDE footage, timed to the voice. Zoom and highlight on the exact line or cell (signaling), wrong in vermillion ✗ and right in bluish green ✓.
5. **Review render:** 1080p (`--scale=1`), a few minutes per chunk → user review.
6. **Lock:** user approves → final 4K render of that chunk (`--scale=2`) → `06-edit/chunks/<chunk>.mp4`.
7. **Final:** concatenate locked chunks; swap in the user's real narration (Whisper re-times); captions and chapters.

## Chunks (from outline-v2)
| # | Chunk | Medium | Assets | Status |
|---|---|---|---|---|
| 1 | **R9 · Conformed dimensions / fan-out** | IDE + anim | `record_r9.py` (prototype ✓), bus matrix anim, rows-multiplying overlay | **Prototype recorded; next: polish + assemble** |
| 2 | Hook · 8 joins vs 3 | IDE | `record_hook.py` | — |
| 3 | What it is · facts, dims, star | Anim | StarScene2 (approved motion) | Motion approved |
| 4 | The method · 4 steps + 10 rules fan out | Anim | new scene | — |
| 5 | R1 · Atomic data | IDE | `record_r1.py` | — |
| 6 | R2 · Business processes | Anim | process cards → fact tables | — |
| 7 | R3 · Date dimension | IDE | `record_r3.py` | — |
| 8 | R4 · One grain (+3 grain types) | IDE + anim | `record_r4.py`, grain-type cards | — |
| 9 | R5 · M:M in facts, no NULL keys | IDE | `record_r5.py` | — |
| 10 | R6 · Flatten many-to-one | Anim + IDE | snowflake fold, `record_r6.py` | — |
| 11 | R7 · Labels in dimensions | IDE | `record_r7.py` | — |
| 12 | R8 · Surrogate keys (Maya moves) | Anim + IDE | eraser vs new row, `record_r8.py` | — |
| 13 | R10 · Requirements vs realities | Anim | scale scene | — |
| 14 | Quiz | Anim | flip cards | — |
| 15 | Recap + next | Anim | rule cards stack | — |

Order rationale: R9 first (flagship demo, prototype exists, proves the IDE + overlay pipeline), then in video order.

## IDE polish list (applies to every IDE chunk)
- Query and results visible together (editor above, results below), not separate tabs.
- Hide results-grid chrome (filter bar, export buttons) where possible; crop or zoom in post otherwise.
- Trim setup time (DB picker, file open) out of the cut; speed-ramp long typing.
- Zoom to the line being typed; highlight the result cell that matters; wrong/right side by side for the reveal.

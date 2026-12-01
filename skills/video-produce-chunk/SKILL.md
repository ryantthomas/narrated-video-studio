---
name: video-produce-chunk
description: End-to-end production of one chunk/episode of the dimensional-modeling YouTube series (~/dimensional-modeling-video), or any future series built on the same pipeline: script → proofs → narration → voice build → IDE recording → Remotion visuals → draft render → self-audit → user review → 4K lock. Use whenever starting, continuing, revising or rendering a chunk, applying user review notes, or re-timing after new narration.
---

# Produce a chunk

Read first, every session: `PROJECT.md` (decisions), then `01-plan/RUNBOOK.md` (checklist + every lesson, with the why).
The checklist table at the top of the RUNBOOK is the canonical order. Do not skip a gate; a gate failure is information, never something to bypass.

## Order (each step's gate must pass before the next)
1. Script `02-script/v2/<c>.md` → `python3 -I 02-script/lint.py 02-script/v2/<c>.md`. Content rules: skill `video-teaching-script`.
2. `.venv/bin/python -I 03-demo/run.py` (proofs + standard-SQL gate) → `.venv/bin/python -I 03-demo/export_<c>_rows.py`. SQL rules: skill `video-sql-standards`.
3. User records: skill `video-record-narration`. Audio FIRST, then IDE (A5).
4. `.venv/bin/python -I 05-audio/build_chunk_audio.py <c>` → `.venv/bin/python -I 05-audio/verify_words.py <c>`.
5. `04-visuals/ide/sync_chunk.sh <c>` — after EVERY narration rebuild that changes timing inside a code segment.
6. Visuals in `04-visuals/remotion/src/<C>Chunk.tsx`: reference lines by text (`idx('opening words')`), never by number; time reveals to word onsets (`W_(line, k)`); numbers on screen come from `src/data/<c>-rows.json`.
7. Draft: `python3 -I 06-edit/render_chunk.py chunk-<c>-draft 06-edit/chunks/<c>-draft.mp4 --scale=0.5 --parallel=2` (`--redo=N,M` = only changed shots; shot N = narration line N−1+1 per the on-screen label). Background run; wait for the notification.
8. Self-audit BEFORE the user sees anything: skill `video-audit-draft`.
9. Open it for the user (`xdg-open`), list what changed and what I found myself.
10. Lock only after approval: final `--scale=2`.

## Standing constraints (user)
- One render at a time, `--parallel` ≤ 2, keep ≥ 4 GB RAM free; code-server only while recording.
- Never pkill a pattern that matches its own command; never trust piped exit codes.
- Review renders always use the user's real voice (no Piper renders).
- Every new lesson → RUNBOOK in the same turn, enforced in code where possible; commit with git.
- Re-mux only (no re-render) when narration gain changes but timing is identical (concat `06-edit/.segments/<dir>/list.txt`).

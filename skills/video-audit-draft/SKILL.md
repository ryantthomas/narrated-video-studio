---
name: video-audit-draft
description: Mandatory self-audit of a rendered draft or final of a video chunk BEFORE showing it to the user — visual sweep, number moments at full resolution, sync, audio gates. Use after every render of the dimensional-modeling series (or any Remotion chunk pipeline) and whenever the user asks "are there other errors?".
---

# Audit a draft before the user sees it

The user should only ever find taste issues, never mechanical ones. Report what I found myself, separately from their notes.

## Visual
1. Contact sheets at 1 fps: `ffmpeg -i <draft> -vf "fps=1,scale=320:-1,tile=8x7" sheet%d.png` → view every sheet.
2. Full-res frame at EVERY number moment, reveal and pop-up (from `timeline.json` word times). Check:
   - each highlighted value sits under ITS OWN column header (A14); nothing clipped, covered or overlapping;
   - boxes/marks cover the whole code they point at, at every zoom (A11);
   - results are on screen before ✓/✗ appear (sync gate covers timing; still look);
   - a new concept's visual doesn't look like an earlier, different concept (A12);
   - no local paths / username anywhere (privacy).
3. Transitions: one frame mid-camera-move per move.

## Audio
- `05-audio/verify_words.py <c>`: every line starts/ends on its scripted word.
- `ffmpeg -i <draft> -af ebur128=peak=true -f null -` → −14 LUFS ±1, peak ≤ −1 dBFS.
- Typing SFX present (both audio tracks muxed: R16). Duration video ≈ audio.
- I cannot judge sound quality: the user's ear is the gate (V0) — say so when audio processing changed.

## Content (teaching)
- Every term used is either in the opening refresher or explained on screen when it first appears, BEFORE the code uses it (S9, S11).
- Every number on screen traces to `03-demo/evidence.json`; the code shown is the exact asserted query.
- Ask: where would a viewer get confused? Propose a pop-up there (A13).

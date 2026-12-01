---
name: video-record-narration
description: Getting the user's narration recorded for a video chunk with the project recorder (05-audio/rec), including adding/rewording/removing script lines and renumbering existing takes. Use whenever the user will record, re-record, or when script lines are inserted, moved or reworded after takes exist.
---

# Record narration

- Launch (a visible window; never run interactive tools in Claude's own shell): `05-audio/rec <c>` = ONLY lines without a take.
  Re-takes: `05-audio/rec <c> 5`, `05-audio/rec <c> 5,7,12`, `05-audio/rec <c> all`.
- Tell the user the exact line numbers + wording to record (a table), and that **E** rewords a line (saved into the script).
- The recorder shows ON SCREEN + CODE context and the previous line for flow; it drops 0.15 s after / 0.25 s before the Enter key.
- Blue Yeti: blinking red = muted. Playback follows the system default output.
- After recording: skill `video-produce-chunk` step 4.

## Inserting / moving / rewording lines when takes exist (runbook V23)
Takes are `05-audio/shots/<c>/lineNN.wav` by POSITION. After editing the script:
1. Build the old→new mapping; move `lineNN*.wav` AND `enh/lineNN*` with a two-phase rename (temp names first).
2. Reworded lines: rename the take to `retired_lineNN*.wav` (so it isn't used) and re-record.
3. Log the mapping in `05-audio/shots/<c>/RENUMBER.json`.
4. Verify: each take's Whisper word count (`enh/lineNN.words.json`) ≈ its new line's word count; list lines still to record.
A stale `enh/` cache is mtime-based and would silently play the WRONG take — never skip step 1's enh move.

## Wording rules
- The take is the source of truth for wording; never adopt ad-libs without asking (V3, V8).
- Placeholders re-inserted whole-word, exact case (`{{hero}}`).

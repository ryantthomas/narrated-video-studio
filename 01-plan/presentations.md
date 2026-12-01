# Using this pipeline for live presentations [general]

The same recordings (synced IDE walkthrough, animations, real data) also work in a talk where the presenter pauses to explain. What changes: **the presenter sets the pace, not the video.**

## Best practices
1. **One clip per point, not one long video** (Mayer's *segmenting* principle: let the presenter set the pace). Cut the walkthrough at each place you'll stop to talk and put one clip on each slide, set to start on click (PowerPoint, Keynote and Google Slides all support this). The clicker then moves to the next clip. Pausing a single long video works in a pinch, but you'll overshoot pause points, show the player controls and scrub in front of the audience.
2. **Every clip ends on a held frame** that shows the result, so the screen stays still while you talk (same rule as I8: hold ≥ 3 s on every result; in a talk, hold until the next click).
3. **Talk or play narration, never both** (*redundancy*). A live talk uses a **silent** render: you narrate live, and the script is your speaker notes. Keep the typing sounds only if the room is quiet.
4. **Recorded demo over live demo.** A recorded walkthrough can't hit Wi-Fi, login or crash failures, and it shows no private paths (the IDE guard already checks that). Keep the live app only as an optional Q&A extra.
5. **Projector-safe visuals:** 16:9 at 1080p. Use larger type than YouTube needs (code ≥ 24 px at 1080p) and keep the WCAG contrast check (`04-visuals/style-frames/contrast.py`), because projectors wash out colour. Zoom in on the code you're talking about (the virtual camera already does).
6. **Signal where to look** (*signaling*): use the highlight boxes and ✓/✗ marks at each pause, so the audience finds the point before you explain it.
7. **Offline and backed up:** store clips inside the deck or next to it, never streamed. Bring a PDF of the slides with a still of each held frame as a fallback.
8. **Rehearse with the clicker** at the real pace. If a pause runs long, the held frame covers it; if it runs short, the next click skips ahead.

## How this maps to the pipeline (when first needed)
- Mark pause points in the script with a `[PAUSE]` cue line. They are the clip boundaries; line timings already exist in `src/data/<c>-timeline.json`.
- Render a silent cut (no narration mux) and split it at the `[PAUSE]` times with ffmpeg (`-c copy` on keyframes, or re-encode for exact cuts), one `.mp4` per slide.
- Export the script's lines between pauses as speaker notes.
- Log the first presentation's lessons in the RUNBOOK like any other.

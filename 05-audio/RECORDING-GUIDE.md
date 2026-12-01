# Recording your narration: one chunk at a time

You record each chunk once it's assembled with the temp voice and you've approved the visuals.
Your take replaces the temp voice; the visuals re-time to *your* pacing automatically.

## Setup (once)
- **Room:** the quietest, softest room you have (a closet of clothes is a classic). Turn off fans, HVAC and fridge hum if you can.
- **Mic:** a USB dynamic mic is ideal. An iPhone (Voice Memos, set to *Lossless*) about 15–20 cm from your mouth also works well.
- **Distance:** about a fist and a half (15 cm) from the mic, slightly off-axis to avoid "p" pops.
- **Level:** loudest words peak around −12 to −6 dB. Never let it clip; quieter is fixable, clipping isn't.
- **Format:** WAV, 48 kHz, 24-bit (or the iPhone's lossless M4A; I'll convert it).

## Reading
- Read the chunk's **narration lines only** (lines starting with `>` in `02-script/v2/<chunk>.md`; ignore the `⟦..⟧` tags and the `[V]`/`[CODE]` cues).
  I'll also hand you a clean, tag-free reading copy per chunk.
- **Pause about 1.5 seconds between lines.** That's how the pipeline finds each line and syncs the visuals to it.
- Stand, or sit up straight. Smile slightly on the friendly lines; it carries into the voice.
- Talk to one person, not "an audience". Conversational and a bit brisk beats announcer voice.
- **Flubs:** just pause, then re-read the *whole* line. Delete the bad take before exporting (Audacity: select, then Delete), or tell me which lines and I'll trim them.
- **Pause-and-predict moments:** don't hold the silence yourself; the edit adds it.

## Hand-off
Save as `05-audio/takes/<chunk>.wav` (e.g. `05-audio/takes/r9.wav`) and tell me. I then:
1. Clean the audio (high-pass, gentle noise reduction, compression, de-ess) and normalize to −14 LUFS (YouTube's target).
2. Split it into lines at your pauses and check the count matches the script (it tells you if a line is missing or extra).
3. Re-time the chunk's visuals to your voice and render the 1080p review.

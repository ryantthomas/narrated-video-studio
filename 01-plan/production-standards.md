# Production Standards (checklist every segment must pass)

## Learning science
| Principle | Source | Rule for this video |
|---|---|---|
| Coherence | Mayer, *Multimedia Learning* (3rd ed., 2020) | No decorative music, B-roll or IDE chrome. Remove anything that doesn't teach. |
| Signaling | Mayer | Consistent color code: **facts = amber, dimensions = blue, keys = gray**. Highlight the line or column being discussed. |
| Redundancy | Mayer | Never put the narration verbatim on screen. On-screen text = keywords, code, labels. Captions are a separate track. |
| Spatial contiguity | Mayer | Labels sit next to what they label, not in a legend. |
| Temporal contiguity | Mayer | A visual appears the moment it is named (Whisper word timings drive the cuts). |
| Segmenting | Mayer | One idea per beat; chapters per segment. |
| Pre-training | Mayer | Name the key terms (fact, dimension, grain) before the full demo uses them. |
| Modality | Mayer | Explain diagrams with voice, not with on-screen paragraphs. |
| Personalization / voice | Mayer | Conversational "you"; human narrator (user). |
| Image | Mayer | No talking head during teaching; optional face only in the intro. |
| Worked example | Sweller; Atkinson et al. 2000 | One retail example, built end to end. |
| Retrieval practice | Roediger & Karpicke 2006 | Pause-and-answer questions before the recap. |
| Short, planned, energetic | Guo, Kim & Rubin, L@S 2014; Brame, *CBE-LSE* 2016 | Tight script, upbeat pace, no lecture-capture feel; series of short parts. |

## Every concept on screen
1. Plain-English line first (graph `plain`).
2. Then the demo or diagram.
3. Analogy only if it helps, with its limit said aloud when it matters (graph `analogy` / `breaks`).

## Visual spec
- Render 3840×2160 (downscales cleanly), 30 fps; code animations 60 fps optional.
- Code: ≤12 lines on screen, font sized to be readable on a phone (≥40 px equivalent at 1080p), one highlighted line at a time.
- Diagrams: Remotion (`04-visuals/remotion`). Real query runs: VHS tapes running the DuckDB CLI (actual output = proof). In every tape, `unset AI_AGENT CLAUDECODE` while hidden (otherwise DuckDB switches to agent-mode output).
- No VS Code: its chrome breaks coherence, and scripted renders are re-renderable. Exception: an optional dbt clip if the modern segment needs one.

## Audio spec
- USB dynamic mic, 10–15 cm, quiet room, record in segments.
- Master to −14 LUFS integrated, true peak ≤ −1 dBTP (YouTube's normalization target).

## YouTube packaging
- Hook in the first 15–30 s (problem → payoff); objectives right after.
- Chapters: first timestamp 00:00, ≥3 chapters, each ≥10 s.
- Human-reviewed captions (.srt) uploaded, not auto-captions.
- Thumbnail 1280×720; 2–3 test variants.
- Description: Kimball techniques page + PDF links, series playlist, timestamps.

## On-screen coding (typed, not pasted)
Typed code works because it is **signaling + segmenting + temporal contiguity** at once: motion pulls the eye
to the new clause, only one clause appears at a time, and it appears as it is spoken. Live-coding studies
(Rubin, SIGCSE 2013; Raj et al., Koli Calling 2018) find it at least as effective as static code and that it
teaches *process* (build-up order, reading errors), which static slides hide.
Rules:
- Type clause by clause, in the order you'd reason about it (FROM/JOIN → WHERE → GROUP BY → SELECT can be explained in that order even if typed top-down).
- Fast human typing speed (≈40–50 ms/char), never real-time slow; boilerplate appears instantly.
- Pause after each clause long enough for the narration line about it (tape Sleeps come from Whisper word timings).
- Always run it. Real output on screen, every time (immediate feedback).
- Wrong query first, then the right one (contrasting cases), and both outputs stay visible side by side.
- Tooling: VHS tapes typing into the DuckDB CLI (syntax highlighting verified). Tapes are generated from the script, so a script edit → re-render.

## Tech stack (explained on screen in the video, ~30 s, as pre-training)
- **DuckDB**: free, one file, runs on a laptop, so viewers reproduce every demo in ~1 minute. Standard SQL that ports to Snowflake/BigQuery/Databricks.
- **Plain SQL for teaching**: the concepts stay visible (no templating noise = coherence).
- **dbt**: what production looks like. The video maps each pattern to dbt (Type 2 → snapshots, FK integrity → relationships tests); the companion repo has a dbt-duckdb version.
- **Companion repo**: generator + build + the 17 proofs, so every claim in the video is runnable by the viewer.

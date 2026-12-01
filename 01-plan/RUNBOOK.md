# Chunk Production Runbook (repeatable; read before every chunk)

Every rule here exists because we hit the problem once. **Prefer "enforced in code" over "remember to".**
This is the project's **lessons-learned register**; anyone can add to it (how: `CONTRIBUTING.md`).

**Lesson format:** `- <ID> **<the rule>.** <what happened> → <why it matters>. Enforced by: <gate/file>, or "manual"`.
IDs = category prefix + next free number, never reused (retired lessons stay, marked ~~struck~~ with the replacing ID).
Prefixes: R Rendering · M Motion · I IDE recording · V Audio · K Typing · A Assembly · S Script and data · SH Shots · D Review drafts · P Process.
Scope tags on each section: **[general]** = applies to any video project built on this pipeline; **[series]** = this series' content/style choices.
Gate: `python3 -I tools/lessons_check.py` (unique IDs, known prefixes; runs in CI).

## The checklist (one chunk) — current pipeline (2026-11-12). Skill: `video-produce-chunk`.
| # | Step | Command / file | Gate (must pass) |
|---|---|---|---|
| 1 | Script | `02-script/v2/<c>.md` (`## Chunk <ID> · <Title> (target <words>)`; cues BEFORE lines; one statement per line; prereq refresher; concepts before the code that uses them) | `python3 -I 02-script/lint.py 02-script/v2/<c>.md` |
| 2 | Proofs + standard SQL | `.venv/bin/python -I 03-demo/run.py` (also runs `sql_gate.py`), then `.venv/bin/python -I 03-demo/export_<c>_rows.py` | all asserts pass; SQL portable on 2 engines |
| 3 | User records | `05-audio/rec <c>` (only lines without a take) · `rec <c> 5` / `5,7` / `all` to redo | silent-take check in the recorder |
| 4 | Voice build | `.venv/bin/python -I 05-audio/build_chunk_audio.py <c>` then `.venv/bin/python -I 05-audio/verify_words.py <c>` | seam, dead-silence, cut-word, loudness (−14 ±1), word gates |
| 5 | IDE + assets | `04-visuals/ide/sync_chunk.sh <c>` (record → convert → copy narration/timeline/marks → typing SFX) | privacy guard, box gate, sync gate |
| 6 | Visuals | `04-visuals/remotion/src/<C>Chunk.tsx`; lines referenced by TEXT (`idx()`), numbers from `src/data/<c>-rows.json` | stills at every reveal / camera keyframe, viewed by me |
| 7 | Draft | `python3 -I 06-edit/render_chunk.py chunk-<c>-draft 06-edit/chunks/<c>-draft.mp4 --scale=0.5 --parallel=2` (`--redo=N,M` for changed shots) | sync gate inside; real exit 0 |
| 8 | Self-audit BEFORE the user sees it | skill `video-audit-draft` | 1 fps sheets + full-res number moments + audio gates |
| 9 | User review → fixes → log lessons here + enforce in code | — | — |
| 10 | Lock | final `--scale=2` (4K) → `06-edit/chunks/<c>.mp4` | user approval |

## Rendering [general]
- R1 **Fonts are vendored** (`public/fonts`, `@remotion/fonts`). Never load fonts from the network (a Wi-Fi drop killed a 35-min render).
- R2 **No raster distortion filters** (feDisplacementMap, feTurbulence per frame, big blurs). Wobble = vector geometry (`roughRect`); soft = radial gradients; static textures baked to PNG (`grain.png`). Otherwise: pixelation and per-frame render timeouts.
- R3 **Scale policy:** tests `--scale=0.5`, review 1080p `--scale=1`, final `--scale=2` (4K). Render **one chunk at a time**; cost ≈ frames × ~0.1 s regardless of resolution.
- R4 Long renders run in the background; open/announce **only if** exit code = 0 **and** the output file exists.
- R5 **Never trust a piped exit code:** use `set -o pipefail` / `${PIPESTATUS[0]}`. (Twice a "success" was a failure.)
- R8 Long chunk renders with OffthreadVideo + Freeze holds can exceed Remotion's 28 s per-frame timeout: always pass `--timeout=120000` for chunk renders (a 25-min render once died at frame 3862).
- R9 **One render at a time.** Two renders of the same chunk (e.g. from two Claude sessions) killed each other. Before rendering: check no `remotion render` is running; hold a lock file `06-edit/.render.lock` for the duration. Memory is tight (~10/14 GB used): use `--concurrency=2` for long chunk renders.
- R10 **Renders are resumable:** `python3 -I 06-edit/render_chunk.py <comp> <out.mp4> [--scale=] [--concurrency=100%]` renders 20 s video-only segments (kept in `06-edit/.segments/`), skips finished ones on re-run, then concats + muxes the narration once. Pausing or killing a render loses at most one segment. Default = all cores (user wants max CPU).
- R11 Segment cache is keyed by a fingerprint of `remotion/src` + `remotion/public` (code, data, footage, voice). Without it, edits could silently reuse stale segments.
- R12 **Speed roadmap:** (1) review in Remotion Studio live preview, render only finals; (2) per-shot content-keyed caching; (3) IDE footage re-encoded all-intra (every frame a keyframe) for fast frame access; (4) optional Remotion Lambda for 4K finals.
- R13 **Memory budget (14 GB laptop):** ONE render at a time, `--parallel` ≤ 2, nothing else heavy alongside (close Remotion Studio, stop code-server when not recording). Two renders + 3 parallel shots + Studio caused memory errors and a session crash. Resumable segments meant nothing was lost.
- R14 **Always leave ≥ 4 GB free** for the user's other apps (user request; Claude desktop failed to open during a render). `render_chunk.py` sizes workers from MemAvailable at ~1.2 GB/worker. Manual renders: `--concurrency=2`.
- R15 Remotion's OffthreadVideo frame cache alone took ~2 GB (code footage): always pass `--offthreadvideo-cache-size-in-bytes=536870912`. Memory model per render process ≈ 0.8 GB base + 0.6 GB/worker; `render_chunk.py` sizes from that to keep ≥ 4 GB free.
- R16 Segments render MUTED, so the final mux must mix EVERY audio track (narration + typing.wav at 0.35). A draft once shipped without the keyboard sounds.
- R6b Process checks match on the process NAME (`comm`), never on command-line text (a 'render running?' check once matched its own launcher).
- R6 Never `pkill -f "<pattern>"` from a command whose own text contains the pattern (it kills itself).
- R7 Verify visually before showing the user: extract frames, zoom-crop at full res, check edges/numbers.

## Motion (user's taste, standing rules) [series · house style]
- M1 Slow and flowing, "like breath and wind": breath ~5.5 s, continuous ink flow (never stepped boil), slow wind, soft springs.
- M2 Life never starts or stops; the attention envelope only eases amplitude (≈0.7 teaching → 1.0 settled → 0.35 code).
- M3 **Text being read never moves.** In code mode the stage breathes (shadow/ink), the code doesn't.
- M6 **Readable cards hold still once landed** (no breath/drift translate): sub-pixel motion makes text shimmer at 1080p (user spotted "subtle jerkiness"). Breathing = shadow offset + flowing ink outline only. Text uses `textRendering: geometricPrecision`.
- M7 **All motion must be SMOOTH** (user: "breathing is good, but it has to be smooth"). Sub-pixel motion of thin lines/text steps between pixels at 1080p30. Fixes: never move read text; supersample (render 4K → deliver 1080p/4K); evaluate 60 fps for final renders (A/B with the user before locking).
- M4 One ink outline per card: fill → header fill (clipped) → divider → outline on top (no double lines).
- M5 Animation only where a picture beats code; one salient motion at a time.

## IDE recording [general]
- I1 Isolated code-server profile (`04-visuals/ide/user-data`, `extensions`); the workspace contains **only** demo files.
- I2 **Privacy:** DB = `workspace/coffee_shop.duckdb` (neutral name, relative path). The DuckDB picker shows absolute paths, so it runs only in the unrecorded `prep()` session. Every recorder calls `guard()` on every snapshot and at the end; it rejects the take if `/home/` or the username is visible.
- I3 The VS Code DuckDB extension bundles an older engine; `03-demo/run.py` writes a v1.1-storage copy automatically.
- I4 Typing hygiene (user settings): auto-close brackets/quotes, suggestions, hovers, parameter hints and auto-indent are all **off**, or scripted typing gets garbled.
- I5 Playwright key names are `ArrowDown`/`ArrowUp` (not `Down`). Playwright needs `python -m playwright install ffmpeg` once for video.
- I6 Clean `out/raw` before recording; take the file from `page.video.path()` (a rejected take once left a partial file that got picked up).
- I7 The recorder writes `marks` (timings) + `boxes` (on-screen positions of the key values) to `<chunk>.marks.json`. The extension's results grid is in an iframe: search **all frames**.
- I8 **Hold ≥ 3 s on every result** before the next action (`*_hold_end` mark), and freeze inside that window. Video vs marks can drift ~0.5 s; never freeze right at a transition.
- I9 Layout via keybindings only (results → group below, refocus editor, close others), so no command palette is ever on camera.
- I10 Typing at 38 ms/char; long boilerplate plays as a **labelled fast-forward** (⏩ N×), never silently sped up.
- I13 **Query + result visible together at every reveal:** the recorder drags the editor/results divider to an exact height (`SASH_Y` in `record_sync.py`; keyboard resize steps are too coarse) and a LAYOUT GATE rejects the take if it isn't there. A 50/50 split hid the last 4 lines of the query at the reveal. Reveal camera = wide (code + result). Re-measure `SASH_Y` if a query grows past 16 lines.
- I12 Freeze a typed query ≥0.25 s **before** its run mark; at the run mark VS Code already shows a "running…" label.
- I11 Queries must fit the editor pane, or the cut plans a scroll. Keep demo SQL as short as best practice allows.

## Audio (user takes) [general]
- V0 **I can't hear.** Meters and Whisper don't judge sound quality: the USER's ear is a required gate (A/B clip, level-matched, labelled on screen) before any audio is used in a chunk.
- V1 Measurements (noise floor, bands) don't capture room echo; never tell the user their mic is "fine" from numbers alone.
- V2 Classic chain = LIGHT only: both channels → HPF 70 Hz → loudness. The heavy chain (denoise + EQ + 3:1 comp, one channel) lost the A/B badly. Enhancement beyond that = AI speech enhancement at moderate strength, A/B'd by ear.
- V10 **Locked voice chain (user A/B, Yeti):** HPF 70 → DeepFilterNet 80% blend → 2:1 comp → per-line −16 LUFS → join with room tone (room tone gets the SAME HPF+DeepFilterNet so gaps match) → chunk −14 LUFS. Implemented in `05-audio/build_chunk_audio.py`.
- V11 Invisible edits = 40 ms equal-power crossfades + room tone taken FROM EACH TAKE (its quietest ≥0.25 s, same chain) + an automatic seam gate (10 ms RMS across every join). A muted/silent room-tone recording once made every join drop out: never trust a room-tone file without checking its level.
- V12 **Recorder UX** (`05-audio/rec <chunk> [line]`, a visible window; never run interactive tools inside Claude's own shell: the user can't see them):
  live meter always on, with "MIC SILENT?" until it hears you; Enter = start/stop; after a take the menu shows at once and playback is interruptible (R = redo immediately);
  E opens a pop-up with just that line (zenity; nano confused the user); a silent take is rejected with "unmute the Yeti"; buffered keys are flushed before each line (an extra Enter once started an accidental take).
- V24 **Recorder queue:** `05-audio/rec <chunk>` records ONLY lines without a take (it used to walk from line 1 and the user had to skip every finished line); `rec <chunk> 5` / `5,7` / `all` for re-takes. Shows the line just before, for flow.
- V13 **Blue Yeti:** blinking red = MUTED (caused 3 silent takes). Side-address (talk into the logo face), cardioid, gain about 1/3, 10–15 cm away.
- V14 Don't make the user sit through playback of a take they already know is a flub.
- V15 Placeholder re-insertion must match whole words, exact case (`\bCustomer A\b`). A case-insensitive match turned "customer and" into "{{hero}}nd" in 5 lines.
- V16 [PAUSE] fills and any take without its own quiet stretch borrow the most recent take's room tone. Gates: background-side seam check + a whole-track dead-silence scan (any 50 ms < −75 dB fails the build). A 5 s predict pause was once dead digital silence.
- V17 **Clicks between clips = the Enter key** (start/stop) recorded at take edges. Trim takes by SPEECH (Whisper first word −0.10 s → last word +0.15 s), never by loudness; the recorder also drops 0.15 s after start and 0.25 s before stop.
- V19 **Cut-off word endings** (user R9 v3: "$114 dollar-", "dimen-"): Whisper ends a word before its soft tail (-s, -ions) by up to 0.6 s. The trim extends to where the voice decays (last 20 ms window > floor + 15 dB, HPF 120). A gate fails the build if a take's voice is still sounding at a hard cap (take stopped mid-word → re-record).
- V21 After every voice build: `.venv/bin/python -I 05-audio/verify_words.py <chunk>` (re-transcribes the built narration; fails on a clipped first/last word).
- V22 **Loudness gate:** narration must measure −14 LUFS ±1 (one-pass loudnorm silently landed at −17). Build = exact gain + look-ahead limiter (−2 dBFS), re-measured until on target. Re-muxing a new narration with identical timing needs no re-render (concat the cached segments' list.txt).
- V23 **Inserting/removing script lines renumbers takes:** move `lineNN*.wav` AND `enh/lineNN*` with one mapping (two-phase rename), log it in `shots/<chunk>/RENUMBER.json`, retire reworded lines' takes (`retired_…`), then verify each take's Whisper word count against its new line. A stale `enh/` cache would otherwise silently play the wrong take (cache is mtime-based).
- V20 The voice build writes Whisper word onsets per line (`words`) to the timeline; time reveals to WORDS ("Now it's $114"), not line starts.
- V18 **Flow:** ~0.3 s between sentences (no dead air); longer silence only at `[PAUSE]` (user).
- S7 **One narration line per statement** (user: "made it so much better to keep up with"); validated, keep for every chunk.
- V9 Plugging in the Yeti makes it the DEFAULT OUTPUT too (its headphone jack). Playback must go to the computer speakers: `wpctl set-default <speaker sink id>` (user preference). Record with `05-audio/rec <chunk> [line]` (visible window, Enter start/stop, live meter, e = edit wording).
- V7 Edits: never join with digital silence. Fill gaps with the take's own room tone + 10–30 ms crossfades; keep natural pauses and breaths.
- V8 Never adopt ad-libbed rewording into the script by default; the user reads the approved script per shot. Wording changes are a deliberate, separate decision.
- V3 The take is the source of truth for *wording*; the gates are for *facts*. Update the script to the spoken words, then re-lint.
- V4 Retakes: always use the LAST clean take of each line; the EDL file records the choice (reviewable, repeatable).
- V5 faster-whisper: decode with ffmpeg to float32 yourself (PyAV version mismatch breaks file input).
- V6 Ask the user to flag noises (e.g. a fork tap) so the EDL can cut them; `cut_after` trims a line at a word.

## Typing (user feedback) [general]
- K1 Human typing rhythm in `record_sync.py`: lognormal per-key delays, longer after spaces/punctuation, occasional think; seeded; fitted to each line's window.
- K2 Typing SFX = the user's real keyboard: record with `05-audio/rec_keys` (3×15 s rounds: typing / space / enter), slice with `05-audio/slice_keys.py` (onset = ≥8 dB step between 5 ms windows), build per chunk with `05-audio/build_typing_sfx.py <chunk>` → `public/<chunk>/typing.wav`, mixed at volume 0.35 under the voice.

## Assembly (Remotion chunk) [general]
- A1 Everything is timed from `timeline.json` (voice lines) and `marks.json` (recording), never hand-typed seconds. New voice take or re-recording → re-times automatically.
- A2 **Virtual camera:** keyframes of (scale, center) in recording pixels, eased, **clamped** so the view never leaves the footage. Typing push-in 1.3×; number close-ups ≈1.6–1.8×; fast-forward wide.
- A3 Highlights sit on the right-aligned number (cell's right end), and the ✓/✗ badge goes to the **left** of the number (never covering digits or falling off the edge).
- A4 Wrong = vermillion + ✗, right = bluish green + ✓, always paired with the icon (never color alone).

- A5 **Audio first, then IDE:** record and approve the narration, build `shots/<chunk>/build/timeline.json`, THEN run `04-visuals/ide/record_sync.py <chunk>`. It types each line's `[SQL]` during that line in real time (start +0.3 s, finish 0.35 s before the line ends, adaptive speed) and runs queries 3.2 s before the reveal line. Footage maps 1:1 to the voice (`recT = sync0 + (t − T0)`): no speed-mapping, no fast-forward.
- A7 **No spoilers:** a query's results must never appear during a "pause and predict". Hold the finished-query frame from the run until the reveal line (the recorder runs ~3 s early so results are ready). Overlays tied to code (marks) disappear when the code leaves the screen.
- A8 IDE footage + typing SFX anchor to the code segment's FIRST LINE START IN THE CURRENT TIMELINE (not the T0 stored at record time). Re-recording earlier lines then shifts everything correctly; re-record the IDE only if lines inside the code segment change.
- A9 **One command for IDE assets:** `04-visuals/ide/sync_chunk.sh <chunk>` (code-server → record → stop → mp4 + intra → copy marks/narration/timeline → typing SFX → sync gate). Run it after EVERY narration rebuild that changes line timings inside a code segment. Manual copies once left the IDE 4 s behind the voice: the checkmarks circled nothing (user R9 v3).
- A10 **Sync gate** `06-edit/check_sync.py` (render_chunk.py runs it and refuses to render on failure): every typed line within ±0.15 s of its narration, results on screen before they're due, every required overlay box located. The recorder schedules keys on ABSOLUTE deadlines (relative sleeps accumulated Playwright overhead: +1.7 s on one long line) and rejects a take that overruns or whose results are late.
- A11 Line marks cover the WHOLE code line (computed from char width), with the label above; never clamp a box to make room for a label (user R9 v3: code ran past the box while zoomed).
- A12 A visual for a new concept must not reuse the look of an earlier one (user R9 v3: the fan-out as cards+threads looked like the fact/dimension diagram). Fan-out = the join's actual result rows as a table.
- A13 Pop-up diagrams are welcome where a viewer could get confused (user R9 v3), e.g. the drill-across picture; pauses are fine when a visual needs time to land.
- A14 **Result close-ups show the column's OWN header.** The results grid left-aligns headers and right-aligns numbers, so a tight zoom on a number put the NEXT column's header right above it ("342" read as refunds). Frame the whole column (`colCam`) + `Spotlight` dims the rest. Found by my own full-video audit, not the user: audit every review draft at 1 fps + full-res stills of each number moment before sending.
- A15 **Reference narration lines by their opening words, never by number** (`N = {fix: idx('The fix for this'), …}` in the chunk). Inserting 5 lines broke every hard-coded index; `idx()` throws if a line's wording changes, so a render can't silently mis-time.
- A6 Foreshadowing: when narration flags a problem before the reveal, mark the culprit line (vermillion box + label, no ✓/✗ yet); the reveal later pays it off.

## Script and data [general + series]
- S1 Every number traces to `evidence.json` (lint-enforced); the lint fails if it parses zero words.
- S5 **Code is narrated clause by clause:** each narration line carries the exact SQL it types, as `[SQL]` lines placed just BEFORE it. One clause per line; never a whole query against one line, never fast-forward code we're teaching. (A whole query typed under 2 lines was unfollowable.)
- S6 Cue lines (`[V]`, `[CODE]`, `[SQL]`, `[PAUSE]`) go BEFORE the narration line they accompany; the recorder shows them ("ON SCREEN" / "CODE THAT TYPES OUT") above the line to say.
- S2 Never start a sentence with `{{company}}` (renders lowercase "the coffee shop"); write "But {{company}}…".
- S3 Integer keys everywhere; join/group on keys; labels ("Customer A") are for people; default rows have NULL natural keys; nothing dated after the as-of date (2026-06-30, enforced by a proof).
- S11 **Introduce a concept BEFORE the code uses it**, and say why the code takes the route it does (user: the durable key "popped out of nowhere"; facts store only customer_key, so the durable key must come through dim_customer — the video never said so).
- S8 **Demo SQL = portable standard SQL, keys only:** explicit `GROUP BY` columns (no DuckDB-only `GROUP BY ALL`), join/group on keys (durable key for SCD2 customers), names joined at the END as labels via the current row. Joining on names looked "really weird" to the user and broke our own S3. The on-screen query is itself an assert in `03-demo/asserts.sql`.
- S9 **Prerequisites + just-in-time terms:** each episode opens with a ~15 s "Before you start" refresher of the 1–2 terms it leans on, pointing to Episode 0; any other term (durable key, FULL JOIN) is explained the moment it appears on screen, with real rows.
- S10 On-screen data rows come from `03-demo/export_<chunk>_rows.py` (cross-checked against evidence.json), never hand-copied.
- S4 Own words, own examples; no Kimball book examples; rule titles paraphrased + cited; `sources/` never in the public repo.

## Shots [general]
- SH1 Render a shot with `python3 -I 06-edit/render_shot.py <chunk> <line>`: frames end BEFORE the next line/pause starts. (A 0.7 s tail once leaked the next line's temp voice into a shot.)

## Review renders = DRAFTS (user, 2026-11-11) [general]
- D1 Every review round uses a **draft**: 15 fps, half scale, draft-light effects (no grain/light/dust), parallel segments, all-intra footage. Target 3–5 min per chunk. `python3 -I 06-edit/render_chunk.py chunk-<id>-draft 06-edit/chunks/<id>-draft.mp4 --parallel=3`
- D2 Revisions re-render only the changed shots: `--redo=9,10` (segments are shot-aligned; others reused).
- D3 Finals only after approval: 4K (`--scale=2`), full effects, 30 or 60 fps per the smoothness A/B.
- D4 Remotion Studio is for scrubbing only: on this laptop it can't play heavy chunks smoothly (user tried).

- D5 **No temp-voice (robot) review renders** (user): the recorder shows ON SCREEN + CODE context per line, so the user records first and every review render uses the real voice. Piper remains only an invisible timing fallback for unrecorded lines.

## Process lessons (meta) [general]
- P1 **Smallest reviewable unit = one shot (one narration line + its visual).** Record a line, render that shot, user approves, next line. Never assemble a whole chunk from one long take.
- P2 Before showing the user anything, check it myself (stills, zoom crops, seam gate, levels). For audio I can't hear: the user's ear is the gate.
- P3 Log every lesson here in the same turn it's learned (user request); prefer code-enforced checks over notes.
- P4 **This repo is publishable (user 2026-12-01): git holds the framework; `.gitignore` keeps out every input/output of specific runs** (sources/, voice takes, key samples, mic.local, media, DBs, generated JSON). The history was restarted on 2026-12-01 because the old one held sources/ and voice takes (backup: `~/dimensional-modeling-video-history-backup.bundle`, never push it). LEAK GATE `tools/leak_gate.py` runs as the pre-commit + pre-push hook (`--install`): local paths, username, words in `.git/info/leak-words` (private email, device ids; also checked against commit authors), sources/ files, takes and media files. New output folder → add it to .gitignore in the same change. Device names live in gitignored `05-audio/mic.local`; scripts locate themselves (no `$HOME/...` paths).

## Reuse (do when building chunk 2) [general · backlog]
- Extract `04-visuals/ide/recorder.py` (prep, guard, type_query, run, locate, marks) so each chunk's recorder is only its queries.
- Extract `remotion/src/ide.tsx` (IdeStage + camera + Highlight + FastForward badge) so each chunk is only its timeline.

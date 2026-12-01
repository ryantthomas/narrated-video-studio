# Narrated Video Studio

A pipeline for making code-tutorial videos where **you narrate** and the computer does the rest. It records your voice line by line, types code into a real IDE in sync with your narration, animates the explanations, renders the video, and checks the result before you see it.

It was built for a dimensional-modeling (data warehousing) series. That series' first chunk, *conformed dimensions*, ships here as the worked example. Git holds the framework (code, scripts, plans, skills). Every recording, render and generated file is git-ignored.

## What's in it

| Folder | What it does |
|---|---|
|  `01-plan/` | `RUNBOOK.md`: the production checklist and every lesson learned, each with the reason behind it. `production-standards.md` and `elements.md` set the quality bar for each element on screen. |
| `02-script/v2/` | Example script format: one statement per line, with `[V]` visual cues and `[SQL]` code blocks. |
| `03-demo/` | Fictional coffee-shop data generator, star-schema build, executable proofs for every on-screen number, and a SQL gate that bans engine-specific shortcuts and requires the same answer on DuckDB and SQLite. |
| `04-visuals/ide/` | Playwright drives an isolated code-server (VS Code) on an absolute key schedule synced to your voice. Gates reject a take if typing overruns, results arrive late, the layout is wrong, or a local path or your username appears on screen. |
| `04-visuals/remotion/` | Remotion (React) composition for the animations and camera moves over the IDE footage. Paper & Ink theme. |
| `05-audio/` | Narration recorder (`rec`): records only the lines still missing, shows the previous line for flow, and rejects silent takes. Voice build: trim, loudness to −14 LUFS, and cut-word and word-clipping gates. Typing sound effects from your own keyboard samples. |
| `06-edit/` | Shot-based renderer with a sync gate. It refuses to render when audio and footage disagree. |
| `skills/` | Step-by-step playbooks for Claude Code (produce a chunk, record narration, audit a draft, SQL standards, teaching script). |

## Lessons learned (the most reusable part)
`01-plan/RUNBOOK.md` is a register of about 100 lessons from real production, each written as a rule with what happened, why it matters, and the code gate that enforces it. Sections are tagged **[general]** (any video project) or **[series]** (this series' style). **Anyone can add one:** open a *Lesson learned* issue, or send a pull request. `CONTRIBUTING.md` explains how.

## Presentations
The same walkthroughs can be used in a live talk where you pause to explain. See `01-plan/presentations.md`: one clip per slide, held end frames, a silent cut with you narrating live.

## Workflow per chunk

```
05-audio/rec <chunk>                                   # record missing lines (opens its own window)
.venv/bin/python -I 05-audio/build_chunk_audio.py <chunk>
.venv/bin/python -I 05-audio/verify_words.py <chunk>
04-visuals/ide/sync_chunk.sh <chunk>                   # record the IDE in sync with your voice
python3 -I 06-edit/render_chunk.py chunk-<chunk>-draft 06-edit/chunks/<chunk>-draft.mp4 --scale=0.5 --parallel=2
```
Every step has a gate. When a gate fails, fix the cause; never bypass it. The full order is in `01-plan/RUNBOOK.md`.

## Setup (Linux)

Tested on Ubuntu with PipeWire.
```
sudo apt install ffmpeg zenity            # PipeWire tools (pw-record, pw-play) ship with Ubuntu
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m playwright install chromium
uv venv .venv-audio --python 3.11 && uv pip install --python .venv-audio/bin/python -r requirements-audio.txt
(cd 04-visuals/remotion && npm ci)
```
- **code-server:** install it and the `chuckjonas.duckdb` extension into `04-visuals/ide/extensions`.
- **Your mic (optional):** put its PipeWire node name in `05-audio/mic.local`. Find it with `pw-cli ls Node`. Without the file, the default input is used.
- **Keyboard sound:** run `05-audio/rec_keys`, then `05-audio/slice_keys.py`. Your samples go to `05-audio/sfx/keys/`, which git ignores.
- **Build the demo data:** `.venv/bin/python -I 03-demo/run.py`

## Windows

Use **WSL2** (Ubuntu) on Windows 11. WSLg passes the microphone and audio through, so the steps above should work there too. This is not tested yet. Everything except the recorder already works on Windows natively: Python, Node/Remotion, ffmpeg, Playwright and code-server. The recorder uses PipeWire (`pw-record`), a terminal pop-up and a Linux key reader, so it needs Linux.

## Not included

- Recordings, renders, and the narrator's keyboard samples.
- The Kimball reference texts (`sources/`, kept locally for fact-checking; `graph/check.py` needs them). Scripts are written in our own words. This project is not affiliated with or endorsed by the Kimball Group.

## License
MIT (see `LICENSE`). Fonts in `04-visuals/remotion/public/fonts` are under the SIL Open Font License.

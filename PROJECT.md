# Dimensional Modeling Video — Project Context

Read this first every session. Update it when a decision changes.
**Before producing any chunk, read `01-plan/RUNBOOK.md`** (checklist + every lesson learned; add new lessons there).

## Goal
Highest-quality YouTube training on Kimball dimensional modeling.
- Core video ≤15 min → then a series (advanced topics) + cheat sheet.
- Audience: modern analytics engineers / data engineers (dbt, cloud warehouses, columnar engines).

## SERIES PLAN (user decision 2026-11-11, supersedes the single 15-min video)
- **Episode 0, Intro:** why Kimball / why dimensional modeling; announces the series covering EVERY rule; introduces the coffee-shop dataset (tables shown) + definitions of the common terms (fact, dimension, grain, keys, surrogate key, conformed dimension…).
- **Episodes 1–10: one video per Kimball rule**, posted IN ORDER as a playlist. Each gets a quick reminder of the terms it uses (Ep0 carries the full glossary).
- Production order ≠ posting order: **Rule 9 is finished first** (pipeline vertical slice) but uploaded only after Rules 1–8.
- **Season 1 = the 10 Essential Rules** (numbered "Rule #N" exactly as Kimball/Ross number them; opening line attributes: "rule 9 of the Kimball Group's 10 essential rules…"; title leads with the concept).
- **Season 2+ = the ~81 Dimensional Modeling Techniques**, organized by KIMBALL'S CATEGORIES (they are NOT numbered: never invent numbers). Title = concept · "Kimball Dimensional Modeling Techniques"; card = category name. Order from `graph/graph.json` prerequisites.
- Numbers on screen always come with a **visual of the actual data rows** (user feedback on R9 review v2).

## Decisions (2026-11-11)
- **v2 SCOPE (supersedes the 33-technique tour):** Kimball's 10 Essential Rules (`sources/ten-rules.txt`) + the 4-step method → `01-plan/outline-v2.md`. Fact-type depth, additivity and SCD 3–7 → series.
- **Code demos = real IDE:** VS Code (code-server) driven by Playwright and recorded; zoom + highlight instead of a cursor. Animation only where a picture beats code.
- On-screen text never shows internal labels (no clock, beat names or "animatic").
- World = "the coffee shop" (no brand name).
- Scope of core video: 4-step process + ~15 everyday techniques on ONE running example. All ~75 techniques → cheat sheet + series.
- Cheat sheet: LINK Kimball's official page + PDF in the description/end screen (source of truth): https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/ and https://www.kimballgroup.com/wp-content/uploads/2013/08/2013.09-Kimball-Dimensional-Modeling-Techniques11.pdf. Our own modern one-pager = optional later. Don't re-host/copy Kimball text (© Kimball Group).
- Voice: user records narration (human voice principle). Optional 10–20s face-cam intro only.
- Code shown TYPED clause-by-clause into DuckDB CLI with real output (user request; textbook-backed).
- Tech stack explained on screen: DuckDB + plain SQL to teach, dbt mapping for production, companion repo.
- Every claim shown happening (wrong vs right), not just stated.
- Visuals: scripted/deterministic renders (Manim/Remotion, VHS/Playwright), not live screen-driving. Sync to user's audio via Whisper word timings.

## Correctness process (good explanations ≠ verification)
1. Every claim in the script traces to `sources/kimball_techniques.txt` (official Kimball Group definitions) — cite technique id inline.
2. Every demo claim is backed by an executable SQL assertion in `03-demo/` (if the query doesn't prove it, it doesn't go in).
3. Analogies checked for where they break; script states the limit when it matters.
4. Modern deviations from Kimball (hashed surrogate keys, OBT, dbt snapshots) labeled explicitly as deviations.
5. Adversarial red-team pass, then user review.

## Brand / art
- Channel: StatsOnStatsOnStats. Style: vector art. Placeholder logo (3 stacked bars) until user draws the real one.
- AI generates nearly all vector art programmatically (cards, icons, diagrams, motion) so everything re-renders.
- User (skilled vector artist, limited time) does hero pieces only: channel logo; optional Maya Chen character; optional thumbnail key art.

- Demo world name: `remotion/src/world.ts` (user 2026-11-11: no brand name, just "the coffee shop"). Script uses {{company}}.

- **Production = chunks** (`01-plan/production-roadmap.md`): build → 1080p review → user approves → 4K lock, one chunk at a time.
- **IDE privacy (user concern):** isolated code-server profile + workspace containing only demo files; DB is `workspace/coffee_shop.duckdb` (neutral name, relative path); the DB picker runs only in an unrecorded `prep()` session; every recorder runs `guard()`, which REJECTS the recording if `/home/` or the username appears anywhere in visible text. Viewers see no browser chrome (Playwright records the page only).
- **Copyright / publishing rules:** teach ideas in our own words (ideas aren't copyrightable, 17 USC 102(b)); own examples, data and diagrams only (no Kimball book examples: replace "store manager's salary" and "attendance sheet"); rule titles = short attributed quotes or paraphrase + cite; `sources/` NEVER goes in the public repo (copies of Kimball/DecisionWorks text, for fact-checking only); description carries a "Not affiliated with or endorsed by the Kimball Group" note + source links; the Piper temp voice is never published.
- **Two repos (user 2026-11-11; updated 2026-12-01):** (1) THIS = the production pipeline; publishable to GitHub (user 2026-12-01): code/plans/skills tracked, every run's inputs/outputs + `sources/` git-ignored, leak gate on commit/push (RUNBOOK P4). (2) PUBLIC tutorial repo = separate folder/repo with only viewer-facing material (coffee-shop data generator, star models, demo SQL per rule, proofs, README). The tutorial repo IS the IDE workspace shown on screen (explorer visible, organized). Generated from this repo; never contains `sources/`, graph, or pipeline code. Not top priority; do before the final IDE recordings.
- **Narration per chunk (user):** the user records their own voice for each chunk before we move on to the next.
- **Modeling conventions (user: "as textbook best practice and realistic as possible"):** every key is an INTEGER. Warehouse surrogate keys are sequential from 1; default rows -1 Unknown / -2 Guest (not applicable); date smart key YYYYMMDD (Kimball's allowed exception). Source natural keys are integers too (customer_id 1001…, product_id 101…, store_id 1…); business codes (SKU, order number SO-…) are attributes or degenerate dimensions, never join keys. Labels are generic and professional ("Customer A, B, C…"), unique by construction. Joins/grouping use keys; names appear only as labels. Default rows have a NULL natural key. The world is "as of" 2026-06-30 (nothing dated after).
- **Motion feel (user):** slow and flowing, like breath and wind. Never jittery or snappy.

## Knowledge system (user 2026-11-12: "keep all of this logged … for this series and future ones")
- Layers: code gates (strongest) → `01-plan/RUNBOOK.md` (lessons + why) → skills in `skills/` (step-by-step playbooks, linked into `~/.claude/skills`) → `CLAUDE.md` (auto-loaded pointer). Git (`main`; leak-gated, public at github.com/ryantthomas/dimensional-modeling-video) records every change.
- Generic pipeline skills (recorder, voice chain, IDE recorder, draft/audit) are written to be reused by future series.

## SQL (user 2026-11-12: "all SQL should be standard … avoid stuff that's not best practice")
- All viewer-facing SQL is portable standard SQL, keys not names; enforced by `03-demo/sql_gate.py` (bans engine shortcuts; on-screen queries must give the same answer on DuckDB and SQLite). Rewrite kept all 19 proofs' numbers identical.

## Who does what
- User: objectives sign-off, script accuracy review, voiceover, optional intro cam, final watch + thumbnail pick.
- AI: research, script, demo data, visuals, assembly, captions, chapters, cheat sheet.

## Layout
- `sources/` — Kimball official technique pages (private reference, not for redistribution)
- `01-plan/` objectives, outline · `02-script/` script + citations · `03-demo/` DuckDB data + SQL asserts
- `04-visuals/` animations, recordings · `05-audio/` narration · `06-edit/` assembly · `07-publish/` title, description, chapters, thumbnail
- `cheatsheet/` our modern cheat sheet

## Tooling (installed 2026-11-11)
- Python: `.venv/` (uv) with duckdb 2.0.0. CLI: `~/.local/bin/duckdb` v2.0.0.
- VHS 0.12.1 + ttyd (`~/.local/bin`) for terminal recordings. Tapes must hide-run `unset AI_AGENT CLAUDECODE` first, or DuckDB prints agent-mode output.
- Fonts vendored in `remotion/public/fonts` (Space Grotesk 500/700, JetBrains Mono 400/700) via @remotion/fonts: renders are offline-safe (a network drop killed animatic render #1).
- Remotion 4.0.542 in `04-visuals/remotion` (`npx remotion render|still src/index.tsx <Comp> out/...`). Uses system Chrome via `remotion.config.ts` because the headless-shell download kept aborting.
- Standards: `01-plan/production-standards.md`.
- Render policy (user, 2026-11-11): animatics/tests at --scale=0.5 for speed; FINAL renders at full 4K (--scale=2), never reduced.

## Teaching graph (`graph/`)
- `graph.json`: all 81 Kimball techniques → episode, prereqs, core-video segment, analogy + where-it-breaks, claims → source + SQL test.
- `python3 -I graph/check.py` (gate; must exit 0) · `--outline` (series order) · `--mermaid` (map diagram).
- Prereq edges are judgment from source text → red-team must review them.

## Status
- [x] Folder + source download (81/81 technique pages → sources/kimball_techniques.txt)
- [x] Teaching graph: 81/81 mapped, 6 episodes, 33 concepts in core, 39 claims, checker passes
- [x] Tooling installed + smoke-tested (VHS frame, Remotion still)
- [x] Plain-English line for all 33 core concepts (checker-enforced)
- [x] Demo: `03-demo/run.py` rebuilds source + star, 17/17 contrasting-case proofs pass (evidence.json = on-screen numbers)
- [x] Typed-code pipeline verified (VHS → interactive DuckDB, highlighting OK)
- [ ] dbt-duckdb version of the star for the companion repo + production mapping
- [x] Per-element production standards → `01-plan/elements.md` (26 elements)
- [x] Style frames A/B/C rendered → `04-visuals/style-frames/` (WCAG contrast check passes: `contrast.py`)
- [x] Style LOCKED: B · Paper & Ink → `remotion/src/theme.ts`; terminal theme `04-visuals/tapes/paper-ink.json` (WCAG-checked; factText #9E5E00 for orange text)
- [x] Motion test v1: `motion-tests/star-schema.mp4` (user: "too PowerPoint")
- [x] Motion test v2: `motion-tests/star-schema-v2.mp4`: Disney 12 principles, alive.ts toolkit, flow into code mode — vector boil, continuous breathing, 4K (awaiting user feedback)
- [x] Motion test v3: `motion-tests/star-schema-v3.mp4` — smooth vector curves (no angles), parallax depth, impact punch, living light
- [x] Objectives + beat outline → `01-plan/outline.md` (5 objectives, 14 beats, 2,180 words, 14:50) — awaiting user review
- [x] Script draft v1 → `02-script/script.md` (1,745 words; lint.py gate passes; m01/m02 verified vs dbt docs)
- [x] Red-team pass 1 → `02-script/redteam.md` (21 findings, all fixed; 18 proofs)
- [x] User review of script v1 + red-team: approved (2026-11-11). Beat 7 density + "trips up almost everyone" = monitor in animatic
- [~] Animatic v1: Piper temp voice (`05-audio/temp-voice/synth.py` → timeline.json, 133 lines, 11.9 min voice+pauses) + `remotion/src/Animatic.tsx` → `06-edit/animatic-v1.mp4` (done, 960x540 test render; ~35 min render time)

- [ ] v2: graph + script rewrite around the 10 Rules
- [x] IDE prototype R9: code-server 4.145.2 + chuckjonas.duckdb ext + Playwright → `04-visuals/ide/out/r9-prototype.mp4` (real results 342/114 → 114/57). IDE reads `03-demo/demo_ide.duckdb` (v1.1 storage; run.py writes it)
- [x] Motion slowed per user ("slow/flowing, like breath and wind"): breath 5.5 s, continuous ink flow (no stepped boil), slow wind, soft springs → `motion-tests/star-schema-v4-slow.mp4`
- [~] R9 chunk: draft v4 (user notes 10/14/15/16/21 fixed + own audit: column spotlight, loudness −14) → `06-edit/chunks/r9-draft.mp4`, awaiting user review. IDE assets: `04-visuals/ide/sync_chunk.sh r9`; gates: check_sync.py, verify_words.py, cut-word + loudness gates in build_chunk_audio.py
- [ ] **Chunk-by-chunk production** → `01-plan/production-roadmap.md` (user decision: build/render/approve one chunk at a time)

## Backlog (not priority)
- **"Psychedelic breath"** (user 2026-11-11): the whole world slowly inhales/exhales on ONE shared rhythm: ink outline thickness swells, shadows deepen/soften, paper light pulses, edges undulate slightly more. SUBTLE, never intense: it is a training video (user). Read text and code stay perfectly still (M3/M6/M7). Prototype as a short A/B clip together with the 30 vs 60 fps smoothness test after the R9 batch notes.

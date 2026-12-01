# Video Elements: textbook standard for each

Format per element: **Standard** (source) → **Our spec** → **Owner** → **Done when**.
`production-standards.md` holds the cross-cutting learning-science rules; this file goes element by element.

---

## A. Learning design

### 1. Learning objectives
- **Standard:** state measurable outcomes up front; objectives drive content and assessment (backward design: Wiggins & McTighe, *Understanding by Design*, 2005). Use observable verbs (Bloom's revised taxonomy: Anderson & Krathwohl, 2001).
- **Our spec:** 4 objectives, each tested by the quiz. Draft: (1) *apply* the 4-step process to a new business process; (2) *declare* a grain in one sentence; (3) *choose* transaction vs periodic vs accumulating fact tables; (4) *identify* the right SCD type and the fact-to-fact join trap.
- **Owner:** AI drafts → user approves.  **Done when:** every objective maps to ≥1 quiz question and ≥1 demo.

### 2. Advance organizer / roadmap
- **Standard:** show the structure before the details (Ausubel, 1960, advance organizers); Mayer's pre-training principle.
- **Our spec:** 5-second visual map of the 4 steps that reappears as a progress marker at each chapter.
- **Done when:** viewer always knows "where we are" (map visible at every chapter start).

### 3. Worked example
- **Standard:** one fully worked example beats many partial ones for novices (Sweller & Cooper, 1985; Atkinson et al., 2000).
- **Our spec:** one online coffee retailer, built from raw tables to a star, end to end. Maya Chen is the recurring character for every edge case.
- **Done when:** no concept introduces a second dataset.

### 4. Contrasting cases
- **Standard:** wrong vs right side by side sharpens the concept (Schwartz & Bransford, 1998).
- **Our spec:** every "never do X" claim is shown failing, with real numbers (`03-demo/evidence.json`).
- **Done when:** graph checker passes (all demo claims have passing asserts).

### 5. Retrieval practice
- **Standard:** testing beats re-study (Roediger & Karpicke, 2006); questions spread through a video reduce mind-wandering (Szpunar, Khan & Schacter, *PNAS* 2013).
- **Our spec:** 2 quick "pause and predict" moments mid-video (predict the fan-out total before it runs) + 3-question quiz before the recap. Answers revealed after a beat.
- **Done when:** each objective has a question; predictions come *before* the reveal.

### 6. Recap and next step
- **Standard:** summarize to consolidate; signpost what's next (series continuity).
- **Our spec:** 20-second recap reusing the roadmap visual; end screen → Episode 2 + Kimball techniques page.

---

## B. Script and voice

### 7. Script
- **Standard:** fully scripted, not ad-libbed, for online video (Guo, Kim & Rubin, 2014: planned pre-production is more engaging than lecture capture). Conversational second person (Mayer's personalization principle).
- **Our spec:** ~140–160 spoken words/min → **≤2,200 words** for 15:00. Every sentence tagged to a graph claim id or marked as connective. Plain-English line first for every concept.
- **Done when:** word budget met; `graph/check.py` passes; red-team pass done; user review done.

### 8. Narration
- **Standard:** human voice (Mayer's voice principle); enthusiasm and a brisk pace increase engagement (Guo et al., 2014).
- **Our spec:** user records it in segments, one take per paragraph, re-recording only flubs. Read to the meaning, not the commas.
- **Owner:** user.  **Done when:** clean takes for all segments, with no breath or room noise above −60 dBFS between phrases.

### 9. Hook (first 30 s)
- **Standard:** open with a problem the viewer has, and payoff early. Most YouTube audience loss happens in the first 30 seconds (YouTube Creator Academy retention guidance).
- **Our spec:** the same business question asked two ways: 8 joins on the raw schema vs 3 on the star, same answer (proved by `hook_same_answer`). No logo intro before the hook.
- **Done when:** concept + promise land by 0:30.

---

## C. Visual design

### 10. Visual system (vector style)
- **Standard:** one consistent design system; consistency lowers extraneous load. Industry motion-design practice: approve **style frames** before animating.
- **Our spec:** flat vector illustration, consistent stroke weight and corner radius, limited palette. Style direction chosen from style frames (`04-visuals/style-frames/`).
- **Done when:** user picks a direction; its values are locked as tokens in `04-visuals/remotion/src/theme.ts`.

### 11. Color
- **Standard:** colorblind-safe palette (Okabe & Ito, 2008); never encode meaning by color alone (WCAG 2.2 SC 1.4.1); contrast ≥4.5:1 for text, ≥3:1 for graphics (WCAG 2.2 SC 1.4.3, 1.4.11).
- **Our spec:** semantic colors fixed across the whole series: **facts = amber/orange**, **dimensions = blue**, **keys = neutral gray**, **wrong = vermillion**, **right = bluish green** (Okabe-Ito hues). Wrong/right also carry an icon (✗/✓).
- **Done when:** every color pair passes the contrast check (scripted).

### 12. Typography
- **Standard:** at most 2 typefaces; on-screen text readable on a phone; keywords only, never narration repeated as text (Mayer's redundancy principle).
- **Our spec:** sans for UI/labels, monospace for code (both open-licensed, from Google Fonts). Minimum text height ≈ 1/20 of frame height for labels; code ≥ 40 px at 1080p; ≤ 7 words per on-screen label.
- **Done when:** every frame is readable at 360p on a phone (spot-check renders).

### 13. Layout and safe areas
- **Standard:** keep text inside graphics-safe (90%) and action inside action-safe (93%) areas (EBU R 95); consistent grid.
- **Our spec:** 12-column grid at 3840×2160; nothing important in the bottom 12% (captions and the YouTube progress bar sit there).
- **Done when:** a render with the safe-area overlay shows no violations.

### 14. Diagrams and animation
- **Standard:** animate only what *changes* (Tversky, Morrison & Bétrancourt, 2002: congruence and apprehension principles); classic animation principles of easing, timing and staging (Thomas & Johnston, 1981); UI-motion durations of 200–500 ms for transitions.
- **Our spec:** tables are vector "cards"; joins draw as lines; Type 2 shows a row sliding in while the old row greys to "Expired"; the fan-out shows rows multiplying. Ease-in-out everywhere, no bounces or spins, one thing moving at a time.
- **Done when:** each animation answers "what is changing, and why does it matter?"
- **Two motion tiers** (user wants life in the video; seductive-details caveat: Harp & Mayer, 1998):
  1. *Teaching motion*: bold and meaningful (cards land, joins draw key → FK row, the FK row lights as its join arrives, rows slide or multiply).
  2. *Ambient life*: ±2.5 px idle drift with a ~8 s period, offset shadows that "drop" on landing, and caption settles. It starts only after a beat settles and never runs during a teaching motion. One salient motion at a time.
- **Disney's 12 principles** (Thomas & Johnston, 1981) are the motion vocabulary. Every scene is reviewed against them:
  1 squash & stretch (volume-preserving landings) · 2 anticipation (the shadow arrives first; a crouch before big moves) · 3 staging (one idea; everything else dims and stills) ·
  4 pose-to-pose for teaching beats, straight-ahead noise for secondary life · 5 follow-through (rows settle after the card; lines twang) · 6 slow in/out (springs) ·
  7 arcs (curved travel) · 8 secondary action (breathing, shared wind, icon life, dust) · 9 timing = weight (the fact table is heavy, dimensions are light) ·
  10 exaggeration of motion, never of numbers · 11 solid drawing (one light source; shadow length tracks height) · 12 appeal.
- **Flow / object constancy:** elements persist and transform between beats instead of cutting (e.g. the fact card unfolds into the terminal).
- **Continuous life (user rule):** everything breathes from frame 0 to the end. Life is never switched on or off; the attention envelope only *eases* its amplitude (≈0.7 during teaching beats → 1.0 settled → 0.35 in code mode).
- **Code mode:** the stage keeps breathing (shadow, outline ink, faint dust), but **text being read never moves**: the terminal body holds still. Code always wins attention.
- **Crispness rule:** no raster distortion filters (feDisplacementMap etc.). All wobble is vector geometry (`roughRect` in `alive.ts`), so edges stay sharp at 4K. Final renders use `--scale=2` (3840×2160).
- Toolkit: `remotion/src/alive.ts`. Reference scene: `StarScene2.tsx` → `motion-tests/star-schema-v2.mp4` (v1 kept for comparison).

### 15. Code on screen
- See `production-standards.md` → *On-screen coding*. Typed clause by clause into the DuckDB CLI, real output, wrong-then-right.
- **Additional spec:** the terminal theme is matched to the chosen style frame; the DuckDB prompt is shortened to something clean.

### 16. Data and demo integrity
- **Standard:** reproducible, deterministic examples; every number shown is real output.
- **Our spec:** `03-demo/run.py` (seeded). Any number in the script must exist in `evidence.json` or in a rendered query output.
- **Done when:** a script number lint finds no orphan numbers.

---

## D. Audio

### 17. Voice processing
- **Standard:** loudness normalized to the platform (YouTube plays back at about −14 LUFS); speech intelligibility first.
- **Our spec:** high-pass ~80 Hz → light noise reduction → gentle compression → de-ess → master to −14 LUFS integrated, ≤ −1 dBTP true peak. Measured with ffmpeg `loudnorm` (scripted).
- **Done when:** the measurement report is in range.

### 18. Music and sound effects
- **Standard:** background music and extraneous sounds *hurt* learning (Moreno & Mayer, 2000, coherence effect).
- **Our spec:** **no music under teaching**. A short music sting only on the intro and end card. Subtle UI sounds only where they signal something (a query running), and quiet. Licensed or royalty-free music only.

---

## E. Packaging and distribution

### 19. Title
- **Standard:** front-load the searchable term, keep it under ~60 characters to avoid truncation, and promise a specific outcome.
- **Our spec:** 3 candidates, e.g. "Dimensional Modeling in 15 Minutes (Kimball, with real SQL)".

### 20. Thumbnail
- **Standard:** 1280×720 and under 2 MB (YouTube spec); readable at small size; ≤ 4 words; high contrast; one focal idea.
- **Our spec:** vector star-schema motif in the channel style, 2–3 variants for YouTube's built-in thumbnail A/B test.

### 21. Description, chapters, links
- **Standard:** chapters need the first timestamp at 00:00, ≥ 3 chapters, each ≥ 10 s (YouTube requirement).
- **Our spec:** chapters = the roadmap steps; links to the Kimball techniques page + PDF, the companion repo, and the series playlist.

### 22. Captions
- **Standard:** accurate captions (accessibility, plus search).
- **Our spec:** generated from the script (not ASR), timed with Whisper, human spot-checked, uploaded as .srt.

### 23. Accessibility
- **Standard:** WCAG 2.2: contrast; no meaning by color alone; no flashing more than 3 times per second (SC 2.3.1).
- **Our spec:** covered by 11, 12 and 22, plus a flash check on transitions.

---

## F. Quality loop

### 24. Fact-check and red team
- **Our spec:** graph checker + 17 proofs + an adversarial review pass (hunting for wrong claims, misleading analogies, and gaps against the Kimball text) + user technical review.

### 25. Pilot viewing
- **Standard:** test with representative learners before release (usability testing / formative evaluation).
- **Our spec:** 2–3 analytics or data engineers watch an unlisted cut, then answer the quiz cold; we fix any objective they miss.

### 26. Post-publish eval loop
- **Standard:** measure, then iterate (the modern eval loop).
- **Our spec:** at day 7 and day 28, review the audience-retention dips (re-cut those beats in the next episode), click-through rate, and comment questions. Learnings go into this file before Episode 2.

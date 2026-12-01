# Core Video: Objectives + Beat Outline (story plan)

**Title (working):** Dimensional Modeling in 15 Minutes (Kimball, with real SQL)
**Audience:** analytics engineers and data engineers. **Runtime:** ≤15:00. **Word budget:** ≤2,200 (at ~150 wpm).
**World:** *the coffee shop* (no brand name, per user) (defined once in `04-visuals/remotion/src/world.ts`; the script writes `{{company}}`), a fictional online coffee roaster (name checked: no existing business found).
Recurring character: **Maya Chen** (moves Austin → Denver; returns her coffee). Guest shoppers = the "Unknown" row.

## Learning objectives (each one is assessed in the video)
| # | By the end you can… | Assessed by |
|---|---|---|
| O1 | **Apply** the 4-step process (process → grain → dimensions → facts) to a new business process | Quiz Q1 |
| O2 | **Declare** an atomic grain in one sentence and **spot** a mixed-grain table | Quiz Q1 + grain demo |
| O3 | **Choose** transaction vs periodic vs accumulating snapshot, and **tell** additive from semi-additive facts | Quiz Q2 |
| O4 | **Choose** SCD Type 1 vs Type 2 from a business requirement | Predict #1 + Quiz Q3 |
| O5 | **Combine** two fact tables correctly (drill across), never with a fact-to-fact join | Predict #2 |

## Beats
Columns: time · words · graph segment(s) · what's on screen (scene → flow into next) · proof (assert) · mode.
Mode: 🎨 diagram (full ambient life) · ⌨️ code (code mode: stage breathes, code holds still).

| # | Time | Words | Beat | Graph | Visual + flow | Proof | Mode |
|---|---|---|---|---|---|---|---|
| 1 | 0:00–0:30 | 75 | **Hook.** "Revenue by region and category for March." In the raw tables that takes 8 joins. Then the tangle *untangles itself* into a star: same answer, 3 joins. | seg 1 | Nine normalized tables as a knot of threads; the threads pull taut and the tables fold into the star (object constancy). | `hook_same_answer` | 🎨→⌨️ |
| 2 | 0:30–0:55 | 60 | **What you'll be able to do** + roadmap. | — | The 4 steps fold out as a paper path along the top edge; it stays as a progress marker for the rest of the video (advance organizer). | — | 🎨 |
| 3 | 0:55–1:25 | 75 | **Our tools.** DuckDB (free, one file, runs anywhere), plain SQL so the ideas stay visible, dbt for production, and a repo so you can run everything. | — | Three small cards drop in; the DuckDB card unfolds into the terminal we'll keep using. | — | 🎨 |
| 4 | 1:25–2:05 | 100 | **Facts and dimensions.** Plain line first, then the register-tape analogy. | seg 1 | The star motion test, refined. | `star_fk_integrity` | 🎨 |
| 5 | 2:05–2:35 | 75 | **Step 1: pick a business process.** Verbs, not nouns. Done in a workshop with the business. | seg 2–3 | The path marker lights step 1. Foldline's processes (order, ship, return) appear as cards; "take an order" is picked up. | — | 🎨 |
| 6 | 2:35–3:35 | 150 | **Step 2: declare the grain.** "One row = one order line." Atomic first. *Wrong vs right:* monthly totals mixed into line rows → revenue doubles. | seg 4 | The map-zoom analogy as a zoom on a paper map → the code card. | `mixed_grain_double_counts`, `atomic_rebuilds_summary` | 🎨→⌨️ |
| 7 | 3:35–5:35 | 300 | **Step 3: dimensions.** Flatten the hierarchy (a snowflake gives the same answer with 3× the joins); surrogate vs durable keys; date dimension + role-playing; junk dimension with readable flags. | seg 5–9 | A dimension card grows its columns; the snowflake splits into 3 cards and folds back flat; the date card "plays" two roles via two name tags. | `snowflake_equals_flat`, `durable_key_spans_versions`, `role_playing_views`, `junk_only_observed_combos` | 🎨/⌨️ |
| 8 | 5:35–7:35 | 300 | **Step 4: facts.** Keys + numbers; the order number as a degenerate dimension; additive vs semi-additive (Maya's points: 939 summed vs 225 real) vs ratios (average of ratios lies); NULL keys silently drop guests → Unknown row. | seg 10–12 | Fact card in focus; bad totals flush vermillion with ✗, correct totals bluish green with ✓. | `semi_additive_balance`, `ratio_of_sums`, `null_fk_drops_rows` | 🎨/⌨️ |
| 9 | 7:35–8:55 | 200 | **Three kinds of fact tables** (+ factless): card swipe / bank statement / package tracking. Watch one order's row fill in as it ships. Promo days with no sale. | seg 13 | Three cards side by side; the accumulating row fills milestone by milestone. | `accumulating_row_updated`, `factless_not_happened` | 🎨/⌨️ |
| 10 | 8:55–10:55 | 300 | **Change over time.** Maya moves. **PREDICT #1:** "With Type 1, where does her Q1 revenue show up?" → Type 1 rewrites history to Denver; Type 2 keeps Austin. Type 0 in one line. dbt snapshots = Type 2 (modern); hashed surrogate keys = labeled deviation. | seg 14 | Maya's customer card: Type 1 = eraser; Type 2 = a new row slides in and the old one greys to Expired. | `type1_restates_history`, `type2_as_was` | 🎨→⌨️ |
| 11 | 10:55–12:45 | 280 | **Scaling out.** Conformed dimensions + bus matrix. **PREDICT #2:** "Maya: $114 of sales, 3 returns. Join the two fact tables: what total?" → $342 (2 × 3 = 6 rows). Then drill across: correct. | seg 15 | Fan-out: rows visibly multiply (exaggerated motion, real numbers), then separate totals line up side by side. | `fact_to_fact_join_inflates`, `drill_across_correct` | 🎨→⌨️ |
| 12 | 12:45–13:45 | 110 | **Quiz** (pause and answer). | — | Three question cards; each answer flips over after a beat. | — | 🎨 |
| 13 | 13:45–14:30 | 110 | **Recap + the 5 classic mistakes** (mixed grain, NULL keys, summing balances, Type 1 by accident, joining facts). | all | The roadmap path replays; each step stamps ✓. | — | 🎨 |
| 14 | 14:30–14:50 | 45 | **Next:** Episode 2 (all SCD types) + Kimball techniques link + repo. | — | End card; the series map (from the graph) folds closed. | — | 🎨 |
| | **14:50** | **2,180** | | | | | |

## Retrieval moments
- **Predict #1 (O4)** in beat 10. **Predict #2 (O5)** in beat 11. Both come *before* the reveal (Szpunar et al., 2013).
- **Quiz:**
  - Q1 (O1/O2): "Foldline wants to analyze website clicks. Name the process and declare the grain." → *One row per click event (atomic).*
  - Q2 (O3): "Inventory on hand per product per day: which fact table type? Can you sum it across days?" → *Periodic snapshot; semi-additive, so no.*
  - Q3 (O4): "Sales wants revenue by the customer's region *at the time of sale*. Which SCD type?" → *Type 2.*

## Coverage check
All 33 core-graph concepts land in beats 4–11 in graph segment order (the checker enforces the prerequisite order). Mentions only (≤1 sentence each): requirements/workshops, snowflake, null dimension attributes, Type 0, flags.

## Open for user review
- Foldline Coffee as the world name?
- Does the 5-objective scope feel right for 15 minutes?

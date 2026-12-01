# Core Video v2: Kimball's 10 Essential Rules (+ the 4-step method)

**Scope (user decision 2026-11-11):** the spine is Kimball's own list, *The 10 Essential Rules of Dimensional Modeling*
(Margy Ross, Kimball Group, May 2009; source text in `sources/ten-rules.txt`), taught with the 4-step design process as the method.
Anything the rules don't cover moves to the series (additivity and ratios, accumulating/factless detail, SCD types 3–7 → episodes 2–3).
**World:** "the coffee shop" (no brand name). Recurring character: Maya Chen.
**Code:** real IDE demos (VS Code, AI-driven and recorded). **Animation:** only where a picture beats code.
**Target:** ~11–12 min (shorter than v1; focused beats padded).

Progress marker on screen: **"Rule 3 of 10"** style (replaces the 4-step path after the method section).
On-screen text never shows internal labels (no clock, beat names or "animatic").

| # | ~Time | Segment | What the viewer sees | Proof (assert) | Medium |
|---|---|---|---|---|---|
| 0 | 0:30 | **Hook:** same question, raw tables (8 joins) vs star (3 joins), same answer | VS Code: two queries side by side, results grids identical | `hook_same_answer` | IDE |
| 1 | 0:45 | **What it is:** facts = measurements, dimensions = descriptions, star schema | Star assembles (the approved motion test) | `star_fk_integrity` | Animation |
| 2 | 0:40 | **The method:** 4 steps: process → grain → dimensions → facts. "And 10 rules keep you honest." | The 4 steps fold out, then the 10 rule cards fan out | — | Animation |
| R1 | 0:55 | **Load atomic data.** The monthly summary can't answer "which weekday sells most?"; atomic rows can, and they rebuild the summary exactly | IDE: summary query fails the question; atomic answers it | `atomic_rebuilds_summary` | IDE |
| R2 | 0:45 | **Model around business processes.** Verbs, not nouns; one atomic fact table per process | Process cards (order, ship, return) each become a fact table | — | Animation |
| R3 | 0:55 | **Every fact table gets a date dimension.** Look up holidays and fiscal periods; one date table plays order date *and* ship date | IDE: holiday sales query; the 41 orders shipped the next month | `role_playing_views` | IDE |
| R4 | 1:05 | **One grain per fact table.** PREDICT: monthly totals appended to line rows, so what's total revenue? $232,162 vs the true $116,081. Then the 3 grain types in one breath | IDE: the wrong total flushes red; animation: transaction / periodic / accumulating cards | `mixed_grain_double_counts` | IDE + anim |
| R5 | 0:55 | **Many-to-many lives in the fact table; its keys are never NULL.** Guest checkouts with NULL keys drop $15,619 from an inner join → point them at a "Guest checkout" row | IDE: the two totals side by side | `null_fk_drops_rows` | IDE |
| R6 | 0:50 | **Many-to-one lives in flattened dimensions.** The snowflake (3 joins) vs flat (1 join), same answer | Animation: product splits into 3 cards and folds flat; IDE: both queries | `snowflake_equals_flat` | Anim + IDE |
| R7 | 0:50 | **Labels and filters live in dimensions.** 'CC' / 'Y' vs 'Credit card' / 'Gift order'; junk dimension, only the 9 combos that occur; "Not applicable", not NULL | IDE: code columns vs decoded dimension | `junk_only_observed_combos` | IDE |
| R8 | 1:15 | **Use surrogate keys.** Maya moves Austin → Denver. Type 1 overwrite rewrites her Q1 ($169 jumps to Denver); a new row with a new surrogate key keeps history. 2 keys, 1 durable ID. dbt snapshots = this pattern; hashed keys = a labeled deviation | Animation: eraser vs new row sliding in; IDE: Q1/Q2 by city | `type1_restates_history`, `type2_as_was`, `durable_key_spans_versions` | Anim + IDE |
| R9 | 1:15 | **Conform dimensions.** Sales + returns share dimensions (bus matrix). PREDICT: join the fact tables → $342 for Maya's $114. Drill across → $114 / $57, right | IDE: fan-out rows multiply (zoom + highlight); then drill-across grid | `fact_to_fact_join_inflates`, `drill_across_correct` | IDE + anim |
| R10 | 0:30 | **Balance requirements and realities.** Design with the business, check what the data can actually support | Animation: the two sides of a scale settle | — | Animation |
| Q | 0:50 | **Quiz:** 3 questions (grain of clicks; NULL key fix; which rule the fan-out broke) | Question cards flip | — | Animation |
| E | 0:30 | **Recap** (10 rule cards stack up) + next episode + links | — | — | Animation |
| | **~11:30** | | | | |

## Learning objectives (v2)
1. **Apply** the 4-step process to a new business process (Quiz Q1).
2. **Recognize** a violation of each of the 10 rules from its symptom: wrong totals, missing rows, rewritten history (predictions + Quiz Q2/Q3).
3. **Fix** the four classic violations with SQL: mixed grain, NULL keys, overwritten history, fact-to-fact joins (IDE demos).

## IDE demo standards
- Real VS Code UI (code-server in the browser), dark-chrome panels hidden: editor + results only (coherence).
- SQL typed clause by clause; real DuckDB results; **zoom + highlight** on the exact cell or line that matters (signaling). No mouse cursor unless pointing helps.
- Each wrong-vs-right pair appears as two tabs or a split view; the bad number is highlighted in vermillion with ✗, the good one in bluish green with ✓.
- The VS Code theme is matched to Paper & Ink (light theme, our palette) so IDE and animation feel like one video.

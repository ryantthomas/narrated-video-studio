---
name: video-teaching-script
description: Content and teaching rules for writing or revising narration scripts for the StatsOnStatsOnStats Kimball series (and future training series) — prerequisites, just-in-time terms, own words, real data, one statement per line, gap analysis. Use when drafting, reviewing or fixing a script, or when the user asks "do we have other gaps?".
---

# Teaching script rules

- Series: Ep0 intro + glossary; Season 1 = Kimball's 10 Essential Rules ("Rule #N" exactly as Kimball numbers them, posted in order); Season 2+ = Kimball's techniques by Kimball's categories (never invent numbers). Titles lead with the concept. See `PROJECT.md`.
- Each episode stands alone (viewers arrive from search): a ~15 s "Before you start" refresher of the 1–2 terms it leans on, then "new to these? → Episode 0" (S9).
- Introduce every other concept at the moment it is needed and BEFORE the code uses it; say why the code takes its route (S11: durable key "popped out of nowhere").
- One statement per narration line; `[SQL]` cue lines go before the line during which they are typed (one clause per line).
- Every number traces to `evidence.json` (lint); show the actual data rows when a number is said.
- Own words and own examples only; no Kimball book examples; attribute rule titles; "not affiliated" note in descriptions.
- Coffee-shop world, generic labels ("Customer A"), integer keys, nothing after 2026-06-30.
- Plain, conversational, the user's voice; no dead air (~0.3 s between sentences), pauses only at `[PAUSE]` or where a visual needs time.

## Gap analysis (do before every recording round)
For each line ask: which terms does a newcomer need? Is each one in the refresher or explained on screen first?
Does the code do anything not yet explained (FULL JOIN, durable key, GROUP BY semantics)? Does any number lack its rows?
Would a sharp data engineer object to the code (non-standard SQL, joining on names, inconsistency with our own rules)?

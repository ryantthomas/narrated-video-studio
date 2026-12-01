# Red-team pass 1 (2026-11-11)

Checked: every narration line against the Kimball source text (`sources/kimball_techniques.txt`), the demo data, verified dbt docs, and how it sounds read aloud.
Result: 21 findings, all fixed. Gates after the fix: 18/18 proofs · lint exit 0 · graph check clean · 1,811 words.

## Data integrity (would be caught by a viewer running the repo)
| # | Finding | Fix |
|---|---|---|
| D1 | World is "as of June 30", but fact_sales had July ship dates | Ship date after the load date → -1 (not yet shipped). New proof `nothing_after_load_date` |
| D2 | Returns dated in July | Generator drops events after AS_OF (refunds $4,630.84 → $4,561.84) |
| D3 | Guests mapped to "Unknown customer", but a guest is *known* to be a guest | Separate member row -2 "Guest checkout" (Kimball: unknown **or** not-applicable default rows) |

## Accuracy vs Kimball / sources
| # | Line | Finding | Fix |
|---|---|---|---|
| R5 | "one customer, one product, one date" | Contradicts role-playing (two dates per row) a minute later | "…one store" |
| R6 | Natural keys | Omitted Kimball's *main* reason: history needs several rows per natural key | Added |
| R7 | Smart date key | Omitted Kimball's caveat: filter on the attributes, not the smart key | Added |
| R10 | NULL FK fix | See D3 | "Guest checkout here, or Unknown when you truly don't know" |
| R12 | "39 promo days" | Unit is product-days | "promoted product-days" |
| R13 | Type 1 | One-sided; implied Type 1 is always wrong | Added when it's right vs dangerous |
| R18 | "learned the 33 you'll use most" | 7 of the 33 were only mentioned; "use most" is unsourced | "covered the 33 core ones" |
| R4 | "the one people skip, and it's the most important" | Unsourced generalization | "people rush… Kimball calls it the pivotal step" |

## Unverified claims (modern-practice honesty)
| # | Finding | Fix |
|---|---|---|
| R2 | "follow along in about a minute" | "a couple of minutes" |
| R3 | "In production you'd usually build… with dbt" (popularity claim) | "you might build" |
| R15 | "many dbt projects use hashed keys" (popularity claim) | States the verified fact (dbt_utils generates hashed keys) + concrete trade-off |

## Pedagogy and ear
| # | Finding | Fix |
|---|---|---|
| R1 | "revenue by region" is ambiguous (store vs customer) | "store region" |
| R9 | "total sales" is ambiguous (gross vs net) | "total sales before discount" |
| R11 | Reading "SO-10623" aloud is noise | "this one order" (number stays on screen) |
| R14 | 3 s predict pauses are short for retrieval | 5 s + on-screen "Pause and predict" |
| R16 | Fan-out reveal never showed *Maya* done right, so the contrasting case was incomplete | "$114 sold, $57 refunded. Exactly right." (new evidence) |
| R16b | "$4,630.84" read aloud is hard on the ear | Totals shown on screen; narration says "match to the cent" |
| R17 | Quiz answer "the process is a click" is awkward | "visitors clicking around the site" |

## Monitoring (user decision 2026-11-11: no change now; re-check in the animatic)
- Beat 7 packs four ideas into ~2 min (flatten, keys, dates/roles, junk). Visual segmenting should carry it; watch it in the animatic.
- "trips up almost everyone" (Beat 10) is rhetoric; keep or cut to taste.

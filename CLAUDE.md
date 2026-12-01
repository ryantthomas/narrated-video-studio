# Dimensional Modeling video series (StatsOnStatsOnStats)

1. Read `PROJECT.md` (decisions, series plan), then `01-plan/RUNBOOK.md` (checklist + every lesson and its why).
2. Use the skills: `video-produce-chunk` (end to end), `video-record-narration`, `video-audit-draft` (before the user sees ANY render),
   `video-sql-standards`, `video-teaching-script`. Their sources live in `skills/` (versioned) and are linked into `~/.claude/skills`.
3. Gates are the rules: never bypass a failing gate; fix the cause. New lesson → RUNBOOK line + code gate in the same turn, then `git commit`.
4. Privacy: no local paths/username on screen; `sources/` (Kimball text) and recordings are git-ignored and never published; `tools/leak_gate.py` (pre-commit/pre-push hook) must pass.
5. Laptop limits: one render at a time, keep ≥ 4 GB RAM free, code-server only while recording.

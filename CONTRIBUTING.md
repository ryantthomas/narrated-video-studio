# Contributing

The most valuable contribution is a **lesson learned**: something that went wrong (or worked unusually well) while producing a video, written so the next person never hits it.

## Add a lesson learned
1. **Propose it:** open an issue with the **Lesson learned** form. No code needed; anyone can do this.
2. **Or add it directly** in a pull request to `01-plan/RUNBOOK.md` (the lessons register):
   - Put it under the matching section. Its ID = the section's prefix + the next free number (`I14`, `V26`…). IDs are never reused.
   - Format: `- <ID> **<the rule>.** <what happened> → <why it matters>. Enforced by: <gate/file>, or "manual"`.
   - Scope: sections tagged **[general]** are for any video project on this pipeline; **[series]** are this series' style/content choices. Make a general lesson general (no series names).
   - Changed or wrong lesson? Strike it (`~~…~~`), point to the replacing ID; don't delete history.
3. **Enforce it in code when you can.** A gate that fails loudly beats a note someone has to remember. Name the gate in the lesson.
4. If the lesson changes a step, update the checklist at the top of the RUNBOOK and the matching skill in `skills/`.

| Prefix | Section | Prefix | Section |
|---|---|---|---|
| R | Rendering | A | Assembly |
| M | Motion | S | Script and data |
| I | IDE recording | SH | Shots |
| V | Audio | D | Review drafts |
| K | Typing | P | Process |

New category? Add its prefix to `tools/lessons_check.py` and this table in the same PR.

## Code changes
- Python runs with `python3 -I` (isolated). SQL follows `skills/video-sql-standards` (portable standard SQL, checked on two engines).
- Never bypass a failing gate; fix the cause.
- Before you push, run the same checks as CI:
  ```
  python3 -I tools/leak_gate.py        # no local paths, usernames, private files
  python3 -I tools/lessons_check.py    # lesson IDs unique, prefixes known
  .venv/bin/python -I 03-demo/run.py   # proofs + standard-SQL gate
  ```
  `python3 -I tools/leak_gate.py --install` runs the leak gate automatically on every commit and push.

## Never commit
Recordings, renders, databases, generated data or reference texts. `.gitignore` and the leak gate block them; if a new tool writes a new kind of output, add it to `.gitignore` in the same PR.

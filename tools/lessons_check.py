"""Lessons-register gate: every lesson in 01-plan/RUNBOOK.md is `- <PREFIX><n> ...`, IDs are unique,
and every prefix is a known category. Run by CI on every pull request."""
import collections, pathlib, re, sys
CATS = {"R": "Rendering", "M": "Motion", "I": "IDE recording", "V": "Audio", "K": "Typing", "A": "Assembly",
        "S": "Script and data", "SH": "Shots", "D": "Review drafts", "P": "Process"}
text = (pathlib.Path(__file__).resolve().parents[1] / "01-plan/RUNBOOK.md").read_text()
ids = re.findall(r"^- ([A-Z]+)(\d+)(b?) ", text, re.M)
errs = [f"unknown category prefix {p}{n} (add it to CATS + CONTRIBUTING.md)" for p, n, _ in ids if p not in CATS]
errs += [f"duplicate lesson id {i}" for i, c in collections.Counter(p + n + b for p, n, b in ids).items() if c > 1]
if errs: sys.exit("LESSONS GATE FAILED:\n" + "\n".join(errs))
print(f"lessons: {len(ids)} ids, unique ✓")

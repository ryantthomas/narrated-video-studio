"""WCAG 2.2 contrast check for each style direction (text >=4.5, graphics >=3.0)."""
import re, sys, pathlib
src = (pathlib.Path(__file__).parent.parent / "remotion/src/StyleFrame.tsx").read_text()
def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b): la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)
bad = 0
for name, body in re.findall(r"(\w+): \{name: '([^']+)'.*?\}", src, re.S) and re.findall(r"(\w+): \{(name: '[^']+'.*?)\},?\n", src, re.S):
    t = dict(re.findall(r"(\w+): '(#[0-9A-Fa-f]{6})'", body))
    checks = [("ink on bg", t["ink"], t["bg"], 4.5), ("muted on bg", t["muted"], t["bg"], 4.5),
              ("ink on card", t["ink"], t["cardFill"], 4.5), ("muted on card", t["muted"], t["cardFill"], 4.5),
              ("fact graphic on bg", t["fact"], t["bg"], 3.0), ("dim graphic on bg", t["dim"], t["bg"], 3.0),
              ("key graphic on card", t["key"], t["cardFill"], 3.0)]
    for label, fg, bg, need in checks:
        r = ratio(fg, bg); bad += r < need
        print(f"{name:10} {label:22} {r:5.2f} {'ok' if r >= need else 'FAIL'}")
sys.exit(1 if bad else 0)

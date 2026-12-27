#!/usr/bin/env python3
"""  python3 scripts/apply-captions.py --shoot dec26 [--md FILE] [--dry]

Applies the After column of the shoot's captions.md to src/data/<shoot>/shots.json (text and **highlight**; timing stays).
Covers reelA, vis and storyB. Run with --dry first: it prints what would change and writes nothing.
Never regenerate captions.md from a generator afterwards: that would overwrite the user's edits.
"""
import argparse, glob, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--shoot", required=True); ap.add_argument("--md"); ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
flat = not os.path.exists(f"src/data/{a.shoot}/shots.json") and a.shoot == "dec17"
path = "src/data/shots.json" if flat else f"src/data/{a.shoot}/shots.json"
md = a.md or next((f for f in glob.glob("../*/captions.md") if os.path.basename(os.path.dirname(f)).lower().startswith(a.shoot + "_")), None)
if not md:
    sys.exit(f"no captions.md found for {a.shoot}; pass --md")

rows = {}
for line in open(md, encoding="utf-8").read().split("\n"):
    if line.startswith("| `"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        rows[c[0].strip("`")] = c[3]
data = json.load(open(path, encoding="utf-8"))
shots = data.get("reelA", []) + data.get("vis", []) + [s for panel in data.get("storyB", []) for s in panel]
used, changed, no_row = set(), 0, []
for s in shots:
    for i, cap in enumerate(s.get("caps", []), 1):
        key = f"{s['id']}#{i}"
        after = rows.get(key)
        if after is None:
            no_row.append(key); continue
        used.add(key)
        if not after:
            continue
        m = re.search(r"\*\*(.+?)\*\*", after)
        text, hl = after.replace("**", ""), m.group(1) if m else None
        old_hl = cap[3] if len(cap) > 3 else None
        if text != cap[2] or hl != old_hl:
            changed += 1
            print(f"{key}: {cap[2]!r} [{old_hl}] -> {text!r} [{hl}]")
            cap[2] = text
            if len(cap) > 3: cap[3] = hl
            else: cap.append(hl)
if changed and not a.dry:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1); f.write("\n")
print(changed, "captions would change" if a.dry else "captions updated")
if set(rows) - used:
    print("rows in the table with no caption:", ", ".join(sorted(set(rows) - used)))
if no_row:
    print(f"{len(no_row)} captions have no row:", ", ".join(no_row))

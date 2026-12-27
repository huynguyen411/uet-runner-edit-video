#!/usr/bin/env python3
"""Tile images into one labelled sheet.  sheet.py OUT.jpg IMG [IMG ...]  (label = file name without extension)."""
import os, sys
from PIL import Image, ImageDraw

out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
cols = min(len(ims), 6)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (w + 8), rows * (h + 8)), "white")
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = (i % cols) * (w + 8), (i // cols) * (h + 8)
    sheet.paste(im, (x, y))
    label = os.path.splitext(os.path.basename(f))[0]
    d = ImageDraw.Draw(sheet)
    d.rectangle((x, y, x + 6 * len(label) + 10, y + 16), fill="black")
    d.text((x + 5, y + 3), label, fill="yellow")
sheet.save(out, quality=88)
print(out)

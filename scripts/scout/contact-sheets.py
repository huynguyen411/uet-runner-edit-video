#!/usr/bin/env python3
"""Labelled contact sheet of one clip span, to pick cuts by eye.

  .work/venv/bin/python scripts/scout/contact-sheets.py SRC_DIR 0026 104 122 [--step 1]

Writes .work/<shoot>/sheets/<clip>_<start>-<end>_<n>.jpg (6 x 2 thumbnails each, labelled "clip Ns").
Uses fast keyframe seeks; ~0.6 s per frame on the 4K HEVC clips.
"""
import argparse, os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from _common import FFMPEG, clips, run, work_for
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("clip"); ap.add_argument("start", type=float); ap.add_argument("end", type=float)
ap.add_argument("--step", type=float, default=2)
ap.add_argument("--wide", action="store_true", help="16:9 source (3840x2160): 384x216 thumbnails, 3 x 4 sheet")
a = ap.parse_args()
WORK = work_for(a.src)
path = clips(a.src)[a.clip]
TW, TH = (384, 216) if a.wide else (216, 384)
COLS, ROWS = (3, 4) if a.wide else (6, 2)
ts, t = [], a.start
while t < a.end: ts.append(t); t += a.step
tmp = tempfile.mkdtemp(dir=WORK)
def grab(t):
    f = f"{tmp}/{t:08.2f}.jpg"
    run([FFMPEG, "-v", "error", "-y", "-ss", str(t), "-i", path, "-an", "-vf", f"scale={TW}:{TH}", "-frames:v", "1", f]); return t, f
with ThreadPoolExecutor(2) as ex: frames = list(ex.map(grab, ts))
os.makedirs(f"{WORK}/sheets", exist_ok=True)
for n, k in enumerate(range(0, len(frames), COLS * ROWS)):
    sheet = Image.new("RGB", (COLS * TW, ROWS * TH))
    for i, (t, f) in enumerate(frames[k:k + COLS * ROWS]):
        im = Image.open(f); ImageDraw.Draw(im).text((4, 4), f"{a.clip} {t:g}s", fill="yellow"); sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))
    out = f"{WORK}/sheets/{a.clip}_{a.start:g}-{a.end:g}_{n}.jpg"; sheet.save(out, quality=80); print(out)

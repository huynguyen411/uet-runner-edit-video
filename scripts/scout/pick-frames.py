#!/usr/bin/env python3
"""Close-up frame sheets to pick the exact moment of an action (e.g. where the boot meets the ball).

  .work/venv/bin/python scripts/scout/pick-frames.py ../Dec19_2026 0120 5.44 6.40 [--step 0.04] [--crop 86,576,994,1536]

Writes .work/<shoot>/pick/pick-1.jpg, pick-2.jpg, ... (3 x 4 tiles each, the time in seconds in the corner) and the full-size frames
f<time>.jpg. Send the sheets to the user and let them name the time. --crop is x0,y0,x1,y1 in 1080x1920 frame pixels.
To read the foot position at the chosen time: tile (tx, ty) -> frame x = x0 + tx*(x1-x0)/360, y = y0 + ty*(y1-y0)/380 (and check with the
full frame f<time>.jpg). Uses Remotion's bundled ffmpeg (HEVC) and Pillow.
"""
import argparse, glob, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from _common import work_for
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("clip"); ap.add_argument("start", type=float); ap.add_argument("end", type=float)
ap.add_argument("--step", type=float, default=0.04)
ap.add_argument("--crop", default="86,576,994,1536")
a = ap.parse_args()
ROOT = os.getcwd()
FF = os.path.join(ROOT, "node_modules/@remotion/compositor-linux-x64-gnu/ffmpeg")
src = glob.glob(os.path.join(a.src, f"DJI_*_{a.clip}_D.MP4"))[0]
x0, y0, x1, y1 = [int(v) for v in a.crop.split(",")]
PICK = os.path.join(work_for(a.src), "pick")
os.makedirs(PICK, exist_ok=True)
font = ImageFont.load_default()
for p in ("/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-Bold.otf", "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf"):
    if os.path.exists(p):
        font = ImageFont.truetype(p, 40)
        break
ts, t = [], a.start
while t <= a.end + 1e-6:
    ts.append(round(t, 2))
    t += a.step
tiles = []
for t in ts:
    f = f"{PICK}/f{t:.2f}.jpg"
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "scale=1080:1920", "-q:v", "2", f], check=True)
    im = Image.open(f).crop((x0, y0, x1, y1)).resize((360, 380))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 150, 52), fill=(0, 0, 0))
    d.text((8, 4), f"{t:.2f}", fill=(255, 230, 0), font=font)
    tiles.append(im)
for k in range(0, len(tiles), 12):
    sheet = Image.new("RGB", (1080, 380 * 4))
    for i, im in enumerate(tiles[k:k + 12]):
        sheet.paste(im, ((i % 3) * 360, (i // 3) * 380))
    out = f"{PICK}/pick-{k // 12 + 1}.jpg"
    sheet.save(out, quality=88)
    print(out)

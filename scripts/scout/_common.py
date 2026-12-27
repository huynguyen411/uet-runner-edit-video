"""Shared helpers for the scouting scripts. Run them with .work/venv/bin/python from the project root."""
import glob, os, re, subprocess
ROOT = os.getcwd()
WORK = os.path.join(ROOT, ".work")
# Remotion's bundled ffmpeg is the ONLY one here that can decode HEVC (DJI footage). It has no fps/tile/hstack filters.
FFMPEG = os.path.join(ROOT, "node_modules/@remotion/compositor-linux-x64-gnu/ffmpeg")

def work_for(src):
    """Scratch folder of one shoot: ../Dec26_2026 -> .work/dec26. Clip numbers repeat between shoots, so caches are never shared."""
    d = os.path.join(WORK, re.sub(r"_\d{4}$", "", os.path.basename(os.path.abspath(src)).lower()))
    os.makedirs(d, exist_ok=True)
    return d

def clips(src):
    """{'0026': '/path/DJI_..._0026_D.MP4', ...}. Never touches the .LRF proxies."""
    out = {}
    for f in sorted(glob.glob(os.path.join(src, "*.MP4"))):
        m = re.search(r"_(\d{4})_D\.MP4$", f)
        if m: out[m.group(1)] = f
    return out

def run(args):
    return subprocess.run(args, check=True, stdout=subprocess.DEVNULL)

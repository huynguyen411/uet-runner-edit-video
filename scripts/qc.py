#!/usr/bin/env python3
"""Check a finished video before posting.

  .work/venv/bin/python scripts/qc.py VIDEO [--out DIR]

Prints PASS / WARN / FAIL for what can be measured, and makes two sheets for what only eyes can judge:
first3s.jpg (the opening) and frames.jpg (the whole video). The yellow box on each tile is Meta's safe area for
Reels ads (top 14%, bottom 35%, sides 6%): a guide for organic posts, not a rule. Exit code 1 on any FAIL.
"""
import argparse, json, math, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TILE_W, TILE_H = 270, 480


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr[-800:]}")
    return r.stdout + r.stderr


def detect(video, flag, filt):
    """Run one analysis filter over the video (-an) or the audio (-vn) stream."""
    return run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", video, flag, "-vf" if flag == "-an" else "-af", filt, "-f", "null", "-")


def spans(log, start_key, end_key, duration):
    starts = [float(x) for x in re.findall(start_key + r":\s*([\d.]+)", log)]
    ends = [float(x) for x in re.findall(end_key + r":\s*([\d.]+)", log)]
    ends += [duration] * (len(starts) - len(ends))  # still running when the video stops
    return ", ".join(f"{a:.1f}-{b:.1f}s" for a, b in zip(starts, ends))


def sheet(video, times, fps, total, out):
    """One pass over the video: pick the frames at `times`, mark the safe area, tile them with their times."""
    w, h = TILE_W, TILE_H
    frames = sorted({min(round(t * fps), total - 1) for t in times})
    pick = "+".join(f"eq(n\\,{n})" for n in frames)
    box = f"drawbox=x={round(w * .06)}:y={round(h * .14)}:w={round(w * .88)}:h={round(h * .51)}:color=yellow@0.7:t=1"
    vf = f"select={pick},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h},{box}"
    with tempfile.TemporaryDirectory() as tmp:
        run("ffmpeg", "-nostdin", "-v", "error", "-i", video, "-an", "-vf", vf, "-fps_mode", "passthrough", f"{tmp}/n%04d.png")
        tiles = []
        for n, png in zip(frames, sorted(Path(tmp).glob("n*.png"))):
            tiles.append(str(png.rename(Path(tmp) / f"{n / fps:05.1f}s.png")))
        run(sys.executable, str(ROOT / "scripts" / "sheet.py"), str(out), *tiles)


def main():
    ap = argparse.ArgumentParser(description="Check a finished video before posting.")
    ap.add_argument("video")
    ap.add_argument("--out", help="default: .work/qc/<video name>")
    a = ap.parse_args()
    video = str(Path(a.video).resolve())
    if not Path(video).is_file():
        sys.exit(f"No such file: {video}")
    out = Path(a.out) if a.out else ROOT / ".work" / "qc" / Path(video).stem
    out.mkdir(parents=True, exist_ok=True)

    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    duration = float(info["format"]["duration"])
    num, den = map(int, v["r_frame_rate"].split("/"))
    rows = []
    add = lambda level, name, detail: rows.append((level, name, detail))

    size = f"{v['width']}x{v['height']}"
    add("PASS" if size == "1080x1920" else "FAIL", "size", size)
    add("PASS" if abs(num / den - 30) < 0.1 else "WARN", "frame rate", f"{num / den:.2f} fps")
    fmt = f"{v['codec_name']} {v.get('pix_fmt', '?')}"
    add("PASS" if fmt == "h264 yuv420p" else "WARN", "video format", fmt)
    add("INFO", "length", f"{duration:.1f} s")

    picture = detect(video, "-an", "blackdetect=d=0.1,freezedetect=n=0.003:d=1.5")
    black = spans(picture, "black_start", "black_end", duration)
    add("WARN" if black else "PASS", "black picture", black or "none")
    still = spans(picture, "freeze_start", "freeze_end", duration)
    add("WARN" if still else "PASS", "still over 1.5 s", f"{still} (fine if meant)" if still else "none")

    if has_audio:
        sound = detect(video, "-vn", "silencedetect=noise=-50dB:d=1.5,ebur128=peak=true:framelog=quiet")
        summary = sound.split("Summary:")[-1]
        loud = float(re.search(r"I:\s*(-?[\d.]+) LUFS", summary).group(1))
        peak = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", summary).group(1)
        add("PASS" if -16 <= loud <= -12 else "WARN", "loudness", f"{loud} LUFS (export aims at -14)")
        add("FAIL" if peak != "-inf" and float(peak) > -1 else "PASS", "true peak", f"{peak} dBFS (limit -1)")
        lead = re.search(r"silence_start: (-?[\d.]+).*?silence_end: ([\d.]+)", detect(video, "-vn", "silencedetect=noise=-50dB:d=0.3"), re.S)
        begins = float(lead.group(2)) if lead and float(lead.group(1)) < 0.05 else 0.0
        add("PASS" if begins <= 0.5 else "WARN", "sound starts", f"at {begins:.1f} s (hook wants 0.5 s or less)")
        quiet = spans(sound, "silence_start", "silence_end", duration)
        add("WARN" if quiet else "PASS", "silence over 1.5 s", quiet or "none")
    else:
        add("WARN", "audio", "no audio track")

    last = max(duration - 0.1, 0)
    fps = num / den
    total = int(v.get("nb_frames") or duration * fps)
    sheet(video, [t for t in (0, .5, 1, 1.5, 2, 2.5, 3) if t < last], fps, total, out / "first3s.jpg")
    step = max(1, math.ceil(duration / 35))
    sheet(video, [float(t) for t in range(0, int(last) + 1, step)] + [last], fps, total, out / "frames.jpg")

    report = "\n".join(f"{level:4}  {name}: {detail}" for level, name, detail in rows)
    (out / "report.txt").write_text(f"{video}\n{report}\n")
    print(report)
    print(f"sheets: {out}/first3s.jpg, {out}/frames.jpg (a frame every {step} s)")
    sys.exit(1 if any(r[0] == "FAIL" for r in rows) else 0)


if __name__ == "__main__":
    main()

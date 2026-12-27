#!/usr/bin/env python3
"""Vietnamese speech-to-text for every DJI clip, in 90 s slices so RAM stays bounded.

  .work/venv/bin/python scripts/scout/transcribe.py SRC_DIR [--model large-v3] [--only 0026,0031]

Writes .work/<shoot>/transcripts/<clip>.json (segments with start/end/text) and all.txt beside them.
The model is biased with a vocabulary prompt ("Ki-lô-mét số một ..."), which matters a lot:
the `small` model mangles Vietnamese. large-v3 int8 needs ~4 GB; run nothing else heavy next to it.
Audio is passed as a numpy array because the installed PyAV rejects faster-whisper's own decoder.
"""
import argparse, json, os, sys, time, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from _common import FFMPEG, clips, run, work_for
from faster_whisper import WhisperModel

PROMPT = ("Ki-lô-mét số một. Ki-lô-mét số hai. Ki-lô-mét số ba. Ki-lô-mét số bốn. Ki-lô-mét số năm. "
          "Ki-lô-mét số sáu. Ki-lô-mét số bảy. Ki-lô-mét số tám. Ki-lô-mét số chín. Ki-lô-mét cuối cùng.")
SR, WIN, OVERLAP = 16000, 90 * 16000, 4 * 16000

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("--model", default="large-v3")
ap.add_argument("--only", default=""); ap.add_argument("--prompt", default=PROMPT)
a = ap.parse_args()
WORK = work_for(a.src)

os.makedirs(f"{WORK}/audio", exist_ok=True); os.makedirs(f"{WORK}/transcripts", exist_ok=True)
model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=8, num_workers=1)
only = [x for x in a.only.split(",") if x]
lines = []
for cid, path in clips(a.src).items():
    if only and cid not in only: continue
    out = f"{WORK}/transcripts/{cid}.json"
    if not os.path.exists(out):
        wav = f"{WORK}/audio/{cid}.wav"
        if not os.path.exists(wav):
            run([FFMPEG, "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), wav])
        w = wave.open(wav); audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        t0, data = time.time(), []
        for st in range(0, len(audio), WIN):
            # vad_filter=True matters: without it silence turns into "subscribe..." / "Cảm ơn" hallucinations.
            segs, _ = model.transcribe(audio[st:st + WIN + OVERLAP], language="vi", vad_filter=True, beam_size=2,
                                       initial_prompt=a.prompt, condition_on_previous_text=False)
            data += [{"start": round(s.start + st / SR, 2), "end": round(s.end + st / SR, 2), "text": s.text.strip()} for s in segs]
        json.dump(data, open(out, "w"), ensure_ascii=False)
        print(cid, len(data), "segments", f"{time.time() - t0:.0f}s", flush=True)
    for s in json.load(open(out)):
        lines.append(f"{cid} {s['start']:7.1f}-{s['end']:7.1f} {s['text']}")
open(f"{WORK}/transcripts/all.txt", "w").write("\n".join(lines) + "\n")
print(f"wrote {WORK}/transcripts/all.txt - grep it for 'ki-lô-mét', 'cuối cùng', 'nước', 'tàu'")

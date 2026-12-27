#!/usr/bin/env python3
"""Word-level timings for chosen cut windows, to time captions and check cut points.

  .work/venv/bin/python scripts/scout/words.py SRC_DIR [--model medium] 0064:0.5-9.5 0068:0.2-7.5 ...

Reads .work/<shoot>/audio/<clip>.wav (made by transcribe.py), transcribes only each window (+0.4 s margin) with
word_timestamps, prints "clip  start-end  word" in ORIGINAL clip seconds and writes .work/<shoot>/words.json.
Medium model, one window at a time: small RAM. Word times drift up to ~0.3 s; trust the audio envelope for cut points.
"""
import argparse, json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from _common import work_for
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("windows", nargs="+", help="clip:start-end (seconds in the original clip)")
ap.add_argument("--model", default="medium")
a = ap.parse_args()
WORK = work_for(a.src)
SR = 16000
model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=8, num_workers=1)
out = {}
for spec in a.windows:
    cid, rng = spec.split(":"); s, e = [float(x) for x in rng.split("-")]
    w = wave.open(f"{WORK}/audio/{cid}.wav")
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    s0 = max(0.0, s - 0.4)
    seg = audio[int(s0 * SR):int((e + 0.4) * SR)]
    segs, _ = model.transcribe(seg, language="vi", vad_filter=True, beam_size=3, word_timestamps=True,
                               condition_on_previous_text=False)
    words = []
    for sg in segs:
        for wd in sg.words or []:
            words.append({"w": wd.word.strip(), "s": round(wd.start + s0, 2), "e": round(wd.end + s0, 2)})
    out[spec] = words
    print(f"== {spec}")
    for wd in words:
        print(f"{cid} {wd['s']:6.2f}-{wd['e']:6.2f} {wd['w']}")
json.dump(out, open(f"{WORK}/words.json", "w"), ensure_ascii=False, indent=1)
print(f"wrote {WORK}/words.json")

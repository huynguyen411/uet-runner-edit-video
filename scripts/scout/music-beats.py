#!/usr/bin/env python3
"""Where does the music get loud? Prints loudness per 2 s, the biggest jump (the drop) and a rough tempo.

  python3 scripts/scout/music-beats.py public/music/video-a-phonk.mp3

Needs numpy and the SYSTEM ffmpeg (mp3 decoding is fine there). Use the drop time to place the music cue:
Reel A: track 12 s is the drop, started so it lands on the first timelapse cut. Story B: jump at ~15 s.
"""
import subprocess, sys, tempfile, wave
import numpy as np
wav = tempfile.mktemp(suffix=".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-ac", "1", "-ar", "22050", wav], check=True)
w = wave.open(wav); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = 512; n = len(a) // hop; fps = sr / hop
rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
on = np.maximum(0, np.diff(rms, prepend=rms[0]))
ac = np.correlate(on - on.mean(), on - on.mean(), "full")[len(on) - 1:]
lags = np.arange(len(ac)); bpm = 60 * fps / np.maximum(lags, 1); m = (bpm >= 70) & (bpm <= 180)
best = lags[m][np.argmax(ac[m])]
win = int(2 * fps)
print(f"duration {len(a) / sr:.1f}s  tempo ~{60 * fps / best:.0f} bpm (rough: phonk is often half-time)")
print("loudness per 2 s:", " ".join(f"{rms[i:i + win].mean() * 100:.0f}" for i in range(0, n, win)))
s1 = int(fps); sm = np.convolve(rms, np.ones(s1) / s1, "valid"); d = sm[s1:] - sm[:-s1]
print(f"biggest loudness jump at ~{(int(np.argmax(d)) + s1) / fps:.1f}s")

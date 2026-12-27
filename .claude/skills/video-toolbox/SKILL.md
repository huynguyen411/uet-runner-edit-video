---
name: video-toolbox
description: How to run the video pipeline - HEVC decoding, proxies, shots.json, transcripts, stills, captions, export and memory limits. Use before cutting, transcribing, previewing or rendering footage, and whenever an ffmpeg or render command fails.
---

# Video tooling (Remotion, Linux)

Run every command from the project root. A **shoot** has a short name ("dec26") that gives all its paths:
raw footage `../Dec26_2026/`, cuts `src/data/dec26/shots.json`, proxies `public/footage/dec26/`, scratch `.work/dec26/`.

## Golden rules
1. Never read `.LRF` files (DJI low-res previews).
2. A system ffmpeg may not decode HEVC. `node_modules/@remotion/compositor-linux-x64-gnu/ffmpeg` does, but has few filters
   (no fps, tile, hstack, drawtext). Use the system one for audio and loudness.
3. **One heavy job at a time** on a 16 GB machine: render (`--concurrency=3`) or transcription, never both. Large speech models can run out of memory.
4. Stop only processes you started. A killed render or cut leaves half-written files: delete and rebuild them.
5. Do not commit footage, music, or members' data.

## Commands
```bash
npm ci
python3 -m venv .work/venv && .work/venv/bin/pip install faster-whisper pillow numpy opencv-python-headless   # once

.work/venv/bin/python scripts/scout/transcribe.py ../Dec26_2026 --model medium --prompt "<a few neutral words about this shoot>"
node scripts/make-proxies.mjs --shoot dec26 [id ...]        # rebuilds a proxy when its cut changed
node scripts/probe-proxies.mjs --shoot dec26                # always after proxies change
python3 scripts/apply-captions.py --shoot dec26 --dry       # then without --dry
node scripts/stills.mjs <CompId> --frames 0,90,300          # one bundle, many stills, plus a labelled sheet
node scripts/stills.mjs <CompId> --captions                 # one still per highlighted caption: check colour and placement
npm run lint                                                # eslint + tsc, must be clean
node scripts/export.mjs <CompId> --shoot dec26 --name <file> # render, loudness + limiter, -small copy, report
npx remotion studio --no-open --port 3000
```

## shots.json
`reelA` is the cut list, `vis` holds extra shots that get proxies without being placed, `pinkPhrases` lists caption phrases shown in pink.
A shot: `id` (proxy name), `clip`, `start`/`end` (seconds in the original), `src` (folder, for footage that is not a DJI clip),
`audio`, `vol`, `speed` (timelapse baked into the proxy), `rate` (playback rate in Remotion), `h` (landscape proxy), `vcrop`, `crop`,
`rot`, `freeze` `{at, frames}`, `stack`, `over`, `caps` `[start, end, text, highlight?, top?]` in original clip seconds.

## Pitfalls already paid for
- Timelapse proxies use `-itsscale`: `-ss` is then on the raw timeline and `-t` on the scaled one. Below about 2x, cut at 1x and set `rate`.
- Check the rotation tag before trusting a frame's orientation.
- Audio can peak at 0 dB after loudness normalisation alone: the export adds a limiter.
- `@remotion/media` `<Video>` takes `objectFit` as a prop. A still of a freeze: `<Freeze frame={0}><Video trimBefore={at}/></Freeze>`.
- Vietnamese text needs `@remotion/google-fonts/BeVietnamPro` with `["vietnamese","latin"]`. Glue phrases with non-breaking spaces.
- Seek each frame exactly when making a time-labelled sheet: a low frame rate export mislabels times.

## Available in Remotion, not used yet (ask before installing anything)
| Need | Option | Note |
|---|---|---|
| Shave pauses in a voiceover | `remotion-markup/silence-detection.md` | ffmpeg only, nothing to install |
| Stop bad line breaks and overflow | `@remotion/layout-utils` `fitText`, `measureText` | |
| Hand-drawn circle or underline | `@remotion/rough-notation` | |
| Text behind a person | `@remotion/video-matting` | needs a capable GPU: check first |

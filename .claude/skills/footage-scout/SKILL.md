---
name: footage-scout
description: Find the right cuts in raw running footage - transcribe Vietnamese speech, look at contact sheets, locate the moments the user describes and prove the timestamps. Use for a new shoot, a corrected timestamp, or "find the part where ...".
---

# Scouting footage

Commands are in `video-toolbox`.

1. **Timestamps the user gives win.** Verify they are plausible; do not argue from a transcript.
2. **Transcribe**, one clip set at a time, with a short neutral prompt. A biased prompt puts its words into the transcript.
   Include clubmates' phone videos (copy them as `<name>.mp4` and point the shot's `src` at that folder).
3. **Look, never guess from text:** `.work/venv/bin/python scripts/scout/contact-sheets.py ../<shoot folder> <clip> <t0> <t1> --step 2`
   (add `--wide` for landscape clips). For an exact instant use `pick-frames.py` and let the user name the time.
4. **Find where speech starts** with loudness per 0.5 s; start the cut just before it.
5. **Word timings** for captions: `.work/venv/bin/python scripts/scout/words.py ../<shoot folder> <clip>:<start>-<end>`.
   Times drift by up to about 0.5 s.
6. **Unclear speech:** send the user that audio window and your best reading, marked as a guess.
7. **People:** ask who is who before naming anyone.

Speech models hallucinate on wind, rain and pure ambience ("Hẹn gặp lại ..."), and return nothing on some real speech:
check with the audio envelope before trusting either.

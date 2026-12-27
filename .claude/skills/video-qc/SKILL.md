---
name: video-qc
description: Quality check for a finished UET Runners video before it is posted - measurable checks (size, loudness, black or frozen picture, silence) plus the by-eye list for opening, faces, name tags, captions, club colours, consent and facts. Use after every export, and when asked to check, review or QC a video, or when it is said to be ready to post.
---

# Video QC (UET Runners)

## 1. Measure

```
.work/venv/bin/python scripts/qc.py <exported.mp4>
```

Prints PASS / WARN / FAIL and writes `first3s.jpg`, `frames.jpg` and `report.txt` to `.work/qc/<name>/`.
A WARN is a question, not a verdict: freeze cards, end cards and pauses are often meant.

## 2. Look at both sheets

Read them as images. A sheet samples the video, so also render or extract frames at every name tag, freeze and cut change.

- **Opening look (first3s):** full-screen vertical, not a close-up selfie (a gag skit opens on the protagonist's face).
- **Faces and tags:** no tag, badge or tracklog over a face; no face cut off by accident.
- **Safe area:** the yellow box is Meta's area for Reels ads. Organic posts have more room, but names, stats and the call to action must not sit under Instagram's caption or buttons.
- **Look:** sky blue first, pink second, solid; no orange or gradient. A calm blurred backdrop behind landscape interviews.

## 3. Retention: hook, hold, ending

### Hook (0-3 s): decides the skip rate
- **H1 Something happens in the first second:** movement, a face talking to the camera, or a trick. No black, fade-in or settling shot.
- **H2 Sound from the start:** first word or beat within 0.5 s (the script reports it).
- **H3 A promise by 2 s, sound off:** action that needs no words, or a title or question saying what the viewer gets. "How far we ran" is not a promise on its own.
- **H4 The first frame works as a cover:** a finished picture, with the title already on it if the video has one.
- **H5 Something to stay for:** a question, a named workout, or a sight people do not see every day.

### Hold (the middle)
- **M1** Something new every few seconds (cut, overlay or fact). **M2** Nothing said or shown twice. **M3** No dead air over 1.5 s.

### Ending: decides how many finish, share and follow
- **E1 Ends within about 2 s of the payoff.** After the best moment there is nothing left to wait for.
- **E2 No dead tail:** end card or route graphic 2 s at most, no fade to black, no drawn-out goodbye.
- **E3 A reason to replay or share:** ends on the group, the punchline or the invite, not on a graphic.

### Verdict
Mark every item pass or fail, with the time, and give the fix for each fail.
- **Hook strong:** H1, H2 and H3 all pass. Otherwise **weak**.
- **Ending strong:** E1 and E2 both pass. Otherwise **weak**.

This is a checklist, not a forecasting model, and has not been tested on club videos. It follows Instagram's advice to hook
within 3 seconds (creators.instagram.com) and its ranking of full watch-through and reshares (about.instagram.com). After
posting, ask for the skip rate and change what did not predict.

## 4. People

- Everyone named has been confirmed, with the honorific they are given. When unsure, ask.
- Each person's first appearance has a tag and about 1 s of freeze; an introduction lasts 3-4 s.
- The story celebrates who showed up. No leaderboard inside a run video, nothing that shames anyone.

## 5. Words and sound

- Read every caption against what is said. Look at Vietnamese diacritics, names and numbers; captions keep their context ("tháng này").
- Claims follow `research-and-cite-facts`.
- Levels come from the script. **Listening is a person's job**: ask them to check voice over music, clicks and effects. Never report it as checked.
- Music and effects are supplied by the requester; a licensed track is credited in the post caption. A subtitled gag cut has no music.

## 6. Report

A short list: what failed (with the time), what needs their eye or ear, what passed. Send the sheet that shows a problem.
Fix only what is agreed, then run the check again. Never commit member data with the fix.

When someone finds a problem this list missed, add it here.

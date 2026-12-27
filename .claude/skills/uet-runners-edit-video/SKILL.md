---
name: uet-runners-edit-video
description: Make videos for the UET Runners running club - Long Run recaps, sign-up gag skits, run invites, race countdown and recap, member spotlights, monthly wraps, interviews and more. Start here for any club video, edit request or feedback; it holds the club's preferences and points to one file per video type.
---

# UET Runners videos

Vertical 1080x1920, 30 fps, H.264 + AAC. Run commands from the project root; tooling is in the `video-toolbox` skill, finding cuts in
`footage-scout`, any claim or number in `research-and-cite-facts`.

## How to work
1. Pick the type below and read its file.
2. Ask once, all gaps together, with a proposed default for each.
3. Transcribe first. Give a readable transcript and agree the arrangement before cutting. The user decides the cuts.
4. Build, send stills of what changed, and wait. Feedback comes in small steps: change only that.
5. Render when told, or when the user says to just make it. Then `scripts/export.mjs`.

## Video types
| Type | File | Length | Status |
|---|---|---|---|
| Long Run recap | `types/long-run-recap.md` | 30-60 s | made |
| Sign-up gag skit | `types/gag-skit.md` | 25-40 s | made |
| Subtitled gag cut | `types/gag-cut.md` | 15-25 s | made |
| Weekly run invite | `types/run-invite.md` | 10-15 s | draft |
| Race countdown / sign-up drive | `types/race-countdown.md` | 15-25 s | draft |
| Race-day recap | `types/race-recap.md` | 45-60 s | draft |
| Member spotlight | `types/member-spotlight.md` | 30-45 s | draft |
| Monthly wrap / awards | `types/monthly-wrap.md` | 30-45 s | draft |
| Street interview | `types/street-interview.md` | 30-45 s | draft |
| New member's first run | `types/first-run.md` | 20-30 s | draft |
| PB / milestone shout-out | `types/shout-out.md` | 8-12 s | draft |
| Route and meeting-point guide | `types/route-guide.md` | 20-30 s | draft |
| Running tip, with sources | `types/running-tip.md` | 30-45 s | draft |
| Behind-the-scenes photo dump | `types/photo-dump.md` | 15 s | draft |
| Year-end wrap | `types/year-end.md` | 60-90 s | draft |

"Made" has been built and accepted once. "Draft" is a starting proposal that nobody has tested: say so, and update the file after the first one.

## Club preferences (keep appending; keep them general)

**Story**
- Celebrate who showed up. Never complain about who did not.
- Cut anything that bores. When in doubt, shorter.

**People**
- First appearance: freeze about 1 s and pop a tag with the name and one stat. The whole introduction is 3-4 s (5.4 s was too long).
- Tags never cover a face: move them onto the body.
- Use honorifics (Anh, Chị, Chú ...). **Ask before naming anyone**; never guess who is who from a picture or a transcript.
- No leaderboard or tally section inside a run video.

**Layout**
- Open full-screen vertical, on scenery or a wide shot, never a close-up selfie. A skit may open on the protagonist's face.
- Landscape interviews: the sharp 16:9 band over a blurred, darkened copy of the same shot. No road b-roll around it.
- Keep mixed layouts; if a face is cropped during a line, cut to other footage and keep the voice.
- A run recap ends on a group selfie, not on a Strava card.

**Text**
- Little text. A call to action is typed text, not a drawn button.
- A caption keeps its context: a tally line without "tháng này" is a flaw. Extend the cut to include it rather than adding words nobody said.
- Captions are Be Vietnam Pro 800, 2-5 words at a time, clear of faces and of the platform's right column and bottom area.

**Colour**
- Sky `#5cc4ff` is the highlight. Pink `#ff6eb4` is the second, for comic or emotional beats. Solid, never a gradient, no orange.
- Constants in `src/lib/club.ts`; list pink phrases as `pinkPhrases` in the shoot's `shots.json`.
- Published videos are not restyled.

**Sound**
- The user supplies all music and recorded effects. Never pick or download any. Simple key clicks may be synthesized.
- Music ducks under speech and makes room for a cheer. A dialogue-only gag cut has none.

## Delivery
Files go to the shoot folder's `export/`, with a `-small` copy to send. Never overwrite a published export: use a new name.
If the music's licence asks for credit, give the line to paste into the post caption.
After exporting, run the `video-qc` skill before calling a video ready to post.

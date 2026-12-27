---
name: research-and-cite-facts
description: Rules for any factual, scientific, health or performance claim that appears in a video (captions, voiceover, cards, graphs) - research it first, use primary sources, never make numbers up, label what is measured versus computed, cite with a tiny source line, and log it. Use whenever a number, percentage, study, physiology term or "research shows" claim is written, spoken, estimated or converted into pace/time, and when the user asks "who wrote this number / which model / is that sourced?".
---

# Research and cite facts (the user will not publish made-up numbers)

Claims in these videos are published under a real person's or the club's name. A pace conversion worked out by simple division, with no
source, was rejected. Never put a number on screen that you cannot trace.

## Rules
1. **Look it up before it goes on screen.** Use WebSearch (standard first, extended for niche facts). Prefer the primary source: PubMed abstract, the journal page, the author's book. Third-party calculators, blogs and reprints are secondary: use them to find the primary, and say so.
2. **Record the exact facts**: authors, year, journal, the paper's English title, design, who was studied, the dose (what they did), the measured result with its number. Check the title and numbers against the PubMed abstract.
3. **Do not overstate.** One study is "một nghiên cứu", not "nhiều nghiên cứu"; state population and conditions (e.g. moderately trained men, 8 weeks, 3x/week). If the user's own spoken line overstates, tell them and offer an on-screen fix; their wording stays their call, but they must know.
4. **Never invent or silently scale numbers.** Anything derived (pace, time, percentage) must come from a **published model** whose equation and source I can cite, with the assumptions stated. A plain proportional conversion is not a model.
   - Say which numbers are measured (from the paper), which are computed (model + inputs), and which are examples (generic, not the user's).
   - If no model can be found, do not show the number: propose a different framing (the percentage alone, or the user's own measured paces from Strava/Garmin).
5. **Say how well verified it is.** If a coefficient or quote was only confirmed on a secondary page, say that to the user and name the primary text to check.
6. **Answer provenance questions plainly**: who produced the number (me, Claude), what method, what is unverified. Then fix it.
7. Anything about health or training that could be taken as advice: keep it neutral ("trong nghiên cứu", "ví dụ"), no promises for the viewer.

## On-screen citation (the user's format)
- A **really small** line directly **under the card**, outside it, white at ~80% with a dark shadow, ~22 px, `*` first.
- **English original title**, then `Author et al., year` and, if it helps, what the number is: `* Aerobic high-intensity intervals improve VO₂max more than moderate training. Helgerud 2007 (+7,2%). Pace: VDOT, Daniels & Gilbert 1979`.
- Computed numbers say how: the model name and authors.
- Subscripts for O₂/VO₂max, also in the source line.

## Log it
Add the claim, the source, what was verified and what was not to `<shoot folder>/sources.md` (create it), so the next video reuses it.

## Verified so far (reuse; re-verify before relying on anything new)
- **Helgerud J, et al. (2007).** *Aerobic high-intensity intervals improve VO2max more than moderate training.* Med Sci Sports Exerc 39(4):665-671. PubMed 17414804.
  40 healthy, moderately trained men, 8 weeks, 3 sessions/week, equal total oxygen uptake. 4x4 min at 90-95% HRmax with 3 min active recovery at ~70%: VO2max +7.2% (15/15 intervals +5.5%); better than long slow distance and lactate-threshold training. Stroke volume rose ~10% (correlational). Running economy improved in all groups, no difference between groups. A single study.
- **Daniels & Gilbert** oxygen-cost model (*Oxygen Power*, 1979; the basis of VDOT): `VO2 [ml/kg/min] = -4.60 + 0.182258 v + 0.000104 v^2`, v in m/min. Coefficients confirmed on third-party VDOT pages only, not on the original book (check Daniels' Running Formula).
  Use: same relative effort and duration, VO2max x 1.07, solve for the new v. Gives ~5.4-5.6% faster, e.g. 7:30 -> 7:07, 6:30 -> 6:10, 6:00 -> 5:41, 5:00 -> 4:44 /km. Dividing the pace by 1.07 (the rejected shortcut) would claim a full 7%.
  Still an illustration, not a prediction for the user; the card must say it is an example.

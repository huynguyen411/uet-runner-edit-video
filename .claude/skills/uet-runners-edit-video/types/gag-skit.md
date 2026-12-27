# Sign-up gag skit (made)

**When:** a funny exchange can carry a club goal (a sign-up target, a challenge). **Length:** 25-40 s.

**Beats**
1. Protagonist's face, frozen and bright: the mission typed under it, then a counter counts up to the current number.
2. "Bước 1" card, then the first part of the real dialogue.
3. "Bước 2" card, then the punchline.
4. The catch reported to camera.
5. End card: counter rolls +1, "+1" floats, confetti, cheer, then the typed call to action.

**Ask for:** the mission sentence, current count and target (never estimate them), the CTA wording, the clip, music and cheer files,
and whether the people may be named on screen.

**Reuse:** `src/compositions/Dec26GagSkit.tsx` (`Typed`, `CountUp`, `Bar`, `Confetti`, `EndCard`, the `segments` list, key clicks in `public/sfx/`).
Keep phrases together with non-breaking spaces. Levels that worked: music 0.55 on cards, 0.13 under speech, 0.25 during the cheer.

# UET Runners – edit video

Videos for UET Runners, built with [Remotion](https://www.remotion.dev) (React).

## Getting started

Requires Node.js 20.19+ (or 22.13+ / 24+).

```console
npm i
npm run dev
```

`npm run dev` opens Remotion Studio, where you can preview and edit the video.

Before previewing, copy the media files into `public/footage/` and `public/music/` (see the README in each folder). These files are not stored in git.

Render the video:

```console
npx remotion render
```

Rendered videos go to `out/` (not stored in git).

## Folder structure

```
public/            every file the video uses (loaded with staticFile)
  brand/           logos, watermarks          → committed
  fonts/           fonts                      → committed
  footage/         source videos and photos   → NOT committed
  music/           background music           → NOT committed
raw/               unused raw material        → NOT committed
out/               rendered videos            → NOT committed
src/
  compositions/    one file per video
  components/      reusable pieces (intro, photo, captions…)
  data/            edit data: cut times, crop regions
  Root.tsx         registers the compositions
.claude/skills/    Remotion skills for Claude Code
```

Convention: media file names use plain ASCII with no spaces (for example `forever-128bpm.mp3`).

## Remotion license

Remotion is free for individuals and teams of up to 3 people. Larger organizations need a [company license](https://www.remotion.dev/docs/license).

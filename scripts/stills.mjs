// Stills from one bundle and one browser, much faster than one `npx remotion still` per frame.
// Usage:
//   node scripts/stills.mjs <CompId> [<CompId> ...] [--frames 0,90,300 | --fractions 0.1,0.5,0.9 | --captions]
//                           [--out DIR] [--scale 0.33] [--all]
// --captions renders one still per highlighted caption (to check colours and placement), however long the video is.
// Files are <CompId>_<frame>.png under --out (default .work/stills), plus a labelled sheet per composition.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, rmSync } from "node:fs";
import { resolve } from "node:path";
import { bundle } from "@remotion/bundler";
import { getCompositions, openBrowser, renderStill } from "@remotion/renderer";

const args = process.argv.slice(2);
const take = (flag, fallback) => {
  const i = args.indexOf(flag);
  return i >= 0 ? args.splice(i, 2)[1] : fallback;
};
const has = (flag) => {
  const i = args.indexOf(flag);
  if (i >= 0) args.splice(i, 1);
  return i >= 0;
};
const captions = has("--captions");
const all = has("--all");
const frames = take("--frames");
const fractions = take("--fractions", "0.1,0.5,0.9");
const OUT = resolve(take("--out", ".work/stills"));
const scale = Number(take("--scale", "0.33"));
if (!all && !args.length) {
  console.error("Name a composition, or pass --all.");
  process.exit(1);
}
mkdirSync(OUT, { recursive: true });

const inputProps = captions ? { logCaptions: true } : {};
const serveUrl = await bundle({ entryPoint: resolve("src/index.ts"), rspack: true, symlinkPublicDir: true });
const browser = await openBrowser("chrome");
try {
  const comps = await getCompositions(serveUrl, { puppeteerInstance: browser, inputProps });
  const picked = all ? comps : args.map((id) => {
    const c = comps.find((x) => x.id === id);
    if (!c) throw new Error(`no composition "${id}". There are: ${comps.map((x) => x.id).join(", ")}`);
    return c;
  });
  for (const composition of picked) {
    const last = composition.durationInFrames - 1;
    const shoot = (frame, output, onBrowserLog) =>
      renderStill({ serveUrl, composition, frame, output, scale, inputProps, puppeteerInstance: browser, onBrowserLog, overwrite: true });
    const made = [];
    if (captions) {
      // step through the video; keep the second sample of each caption, when its pop-in has finished
      const seen = new Map();
      for (let f = 0; f <= last; f += 9) {
        let text = null;
        const out = resolve(OUT, `${composition.id}_${String(f).padStart(5, "0")}.png`);
        await shoot(f, out, (log) => {
          if (log.text.startsWith("CAPTION|")) text = log.text.slice(8);
        });
        const n = text ? (seen.get(text) ?? 0) + 1 : 0;
        if (text) seen.set(text, n);
        if (n === 2) made.push(out);
        else rmSync(out);
      }
      console.log(composition.id, made.length, "highlighted captions");
    } else {
      const list = frames
        ? frames.split(",").map(Number)
        : fractions.split(",").map((x) => Math.round(Number(x) * last));
      for (const f of list) {
        const out = resolve(OUT, `${composition.id}_${String(f).padStart(5, "0")}.png`);
        await shoot(Math.min(last, f), out);
        made.push(out);
      }
      console.log(composition.id, made.length, "stills");
    }
    const py = resolve(".work/venv/bin/python");
    if (made.length && existsSync(py))
      spawnSync(py, [resolve("scripts/sheet.py"), resolve(OUT, `${composition.id}_sheet.jpg`), ...made], { stdio: "inherit" });
  }
} finally {
  await browser.close({ silent: true });
}

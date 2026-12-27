// Cuts the source clips into small 30fps proxies. Uses Remotion's bundled ffmpeg: the system one has no HEVC decoder.
// Usage: node scripts/make-proxies.mjs --shoot dec26 [--src DIR] [--shots FILE] [id ...]   (no ids = everything)
//
// Each proxy gets <id>.cut.json beside it with the settings it was cut with; a changed cut is rebuilt by itself.
// Shot fields: h:true = landscape source -> 1280x720 proxy (no crop); rot:"cw"|"ccw" = turn the decoded frame
// (the bundled ffmpeg already honours the rotation tag); `over: [...]` = muted cutaways that also get a proxy.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { relative, resolve } from "node:path";
import { proxyList, shootPaths, take } from "./_shoot.mjs";

const args = process.argv.slice(2);
const paths = shootPaths(args);
const src = take(args, "--src", paths.folder);
if (!src) {
  console.error(`No raw footage folder found for ${paths.shoot}; pass --src`);
  process.exit(1);
}
const SRC = resolve(src);
const OUT = resolve(paths.footage);
const FFMPEG = resolve("node_modules/@remotion/compositor-linux-x64-gnu/ffmpeg");
const FFPROBE = resolve("node_modules/@remotion/compositor-linux-x64-gnu/ffprobe");
mkdirSync(OUT, { recursive: true });

const shots = JSON.parse(readFileSync(paths.shots, "utf8"));
const dims = (s) => {
  if (s.h) return { w: 1280, h: 720 };
  if (s.strip !== undefined) return { w: 1080, h: 640 }; // one panel of a stacked roll, cut from portrait footage; strip = 0 (top) .. 1 (bottom)
  if (s.panel) return { w: 1080, h: s.track ? 1920 : 640 };
  return { w: 1080, h: 1920 };
};

// A shot may carry `src` (a folder) for footage that is not a DJI clip, e.g. a clubmate's phone video "12595.mp4".
const findClip = (n, dir = SRC) => {
  const f = readdirSync(dir).find((x) => x.endsWith(`_${n}_D.MP4`) || x === `${n}.mp4`);
  if (!f) throw new Error(`clip ${n} not found in ${dir}`);
  return resolve(dir, f);
};
const inputOf = (s) => (s.stab ? resolve(s.stab) : findClip(s.clip, s.src ? resolve(s.src) : SRC));
const framesIn = (file) =>
  parseInt(spawnSync(FFPROBE, ["-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", file]).stdout.toString(), 10);

const ffmpegArgs = (s) => {
  const { w, h } = dims(s);
  const speed = s.speed ?? 1;
  const turn = s.rot === "cw" ? "transpose=1," : s.rot === "ccw" ? "transpose=2," : "";
  // vcrop:true = cut a full-height 9:16 window from the middle of a 4K landscape clip (shot has no h, so it outputs 1080x1920)
  const vf = s.strip !== undefined
    ? `crop=iw:iw*640/1080:0:(ih-iw*640/1080)*${s.strip},scale=${w}:${h}`
    : s.vcrop
    ? `crop=1214:2160,scale=${w}:${h}`
    : s.crop
    ? `crop=1728:1024:0:${s.crop.y},scale=${w}:${h}`
    : `${turn}scale=${w}:${h}`;
  const a = ["-v", "error", "-y"];
  if (speed > 1) a.push("-itsscale", String(1 / speed));
  // With -itsscale, -ss is read on the RAW timeline but -t on the scaled one.
  a.push("-ss", String(s.start), "-t", String((s.end - s.start) / speed), "-i", inputOf(s));
  a.push("-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p");
  if (s.audio && speed === 1) a.push("-c:a", "aac", "-b:a", "160k", "-ac", "2"); else a.push("-an");
  return a;
};

let failed = 0;
for (const s of proxyList(shots)) {
  if (args.length && !args.includes(s.id)) continue;
  const out = resolve(OUT, `${s.id}.mp4`);
  const record = resolve(OUT, `${s.id}.cut.json`);
  const a = ffmpegArgs(s);
  const settings = JSON.stringify(a.map((x) => (x.startsWith("/") ? relative(process.cwd(), x) : x)));
  if (existsSync(out)) {
    if (existsSync(record)) {
      if (readFileSync(record, "utf8") === settings) { console.log("skip", s.id); continue; }
      console.log("cut changed:", s.id);
    } else {
      // made before settings were recorded: keep it if its length matches the cut
      const planned = ((s.end - s.start) / (s.speed ?? 1)) * 30;
      if (Math.abs(framesIn(out) - planned) <= 3) { writeFileSync(record, settings); console.log("kept", s.id); continue; }
      console.log("length differs from the cut:", s.id);
    }
  }
  const t = Date.now();
  const r = spawnSync(FFMPEG, [...a, out], { stdio: "inherit" });
  if (r.status === 0) writeFileSync(record, settings);
  else failed++;
  console.log(r.status === 0 ? "ok  " : "FAIL", s.id, `${((Date.now() - t) / 1000).toFixed(1)}s`);
}
if (failed) process.exit(1);

// Render a composition and deliver it: loudness-normalised and limited, plus a small copy to send, plus a report.
// Usage: node scripts/export.mjs <CompId> --shoot dec26 --name dec26-reel-v5 [--out DIR] [--force]
// Writes to ../Dec26_2026/export/ unless --out is given. Never overwrites an export without --force.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { shootPaths, take } from "./_shoot.mjs";

const args = process.argv.slice(2);
const paths = shootPaths(args);
const name = take(args, "--name");
const outDir = take(args, "--out", paths.folder ? `${paths.folder}/export` : null);
const force = args.includes("--force");
const [comp] = args.filter((a) => a !== "--force");
const stop = (msg) => {
  console.error(msg);
  process.exit(1);
};
if (!comp || !name) stop("Usage: node scripts/export.mjs <CompId> --shoot <name> --name <file name without .mp4>");
if (!outDir) stop("No shoot folder found; pass --out");
if (spawnSync("pgrep", ["-f", "remotion render|faster_whisper|transcribe\\.py"]).status === 0)
  stop("A render or transcription is already running (15 GB box: one heavy job at a time).");

const final = resolve(outDir, `${name}.mp4`);
const small = resolve(outDir, `${name}-small.mp4`);
if (!force && existsSync(final)) stop(`${final} exists. Pick a new --name, or --force.`);
mkdirSync(outDir, { recursive: true });
mkdirSync("out", { recursive: true });
const raw = resolve("out", `${name}.mp4`);
const BIN = "node_modules/@remotion/compositor-linux-x64-gnu";
const run = (cmd, a) => {
  if (spawnSync(cmd, a, { stdio: "inherit" }).status !== 0) stop(`failed: ${cmd} ${a.join(" ")}`);
};
const read = (cmd, a) => {
  const r = spawnSync(cmd, a, { encoding: "utf8" });
  return r.stdout + r.stderr;
};

run("npx", ["remotion", "render", "src/index.ts", comp, raw, "--concurrency=3"]);
const hasAudio = read(`${BIN}/ffprobe`, ["-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", raw]).trim() !== "";
// the system ffmpeg has the audio filters (and no libx264): video is copied
run("ffmpeg", ["-v", "error", "-y", "-i", raw, "-c:v", "copy",
  ...(hasAudio ? ["-af", "loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.7:level=disabled", "-ar", "48000", "-c:a", "aac", "-b:a", "192k"] : []),
  final]);
run(`${BIN}/ffmpeg`, ["-v", "error", "-y", "-i", final, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "28", "-preset", "veryfast", "-c:a", "copy", small]);

console.log(read(`${BIN}/ffprobe`, ["-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration", "-of", "compact", final]).trim());
if (hasAudio) {
  const vol = read("ffmpeg", ["-hide_banner", "-i", final, "-vn", "-af", "volumedetect", "-f", "null", "-"]);
  const mean = /mean_volume: (.*) dB/.exec(vol)?.[1];
  const max = /max_volume: (.*) dB/.exec(vol)?.[1];
  console.log(`audio: mean ${mean} dB, peak ${max} dB${Number(max) > -0.5 ? "  <-- clipping risk" : ""}`);
}
console.log(final);
console.log(small);

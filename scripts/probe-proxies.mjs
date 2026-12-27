// Writes the real frame count of each proxy to the shoot's proxy-meta.json.
// Usage: node scripts/probe-proxies.mjs --shoot dec26 [--shots FILE]
import { spawnSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { proxyList, shootPaths } from "./_shoot.mjs";

const paths = shootPaths(process.argv.slice(2));
const FFPROBE = resolve("node_modules/@remotion/compositor-linux-x64-gnu/ffprobe");
const out = {};
for (const s of proxyList(JSON.parse(readFileSync(paths.shots, "utf8")))) {
  const r = spawnSync(FFPROBE, ["-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", `${paths.footage}/${s.id}.mp4`]);
  const n = parseInt(r.stdout.toString(), 10);
  if (Number.isFinite(n)) out[s.id] = n; else console.warn("no proxy yet:", s.id);
}
if (!Object.keys(out).length) {
  console.error(`Nothing measured in ${paths.footage}; ${paths.meta} left as it was.`);
  process.exit(1);
}
writeFileSync(paths.meta, JSON.stringify(out, null, 2) + "\n");
console.log(Object.keys(out).length, "proxies measured");

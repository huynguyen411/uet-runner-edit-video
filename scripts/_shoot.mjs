// Shared by the pipeline scripts: one short shoot name ("dec26") gives every path of that shoot.
//   raw footage ../Dec26_2026 · cuts src/data/dec26/shots.json · proxies public/footage/dec26
// A second cut list of the same shoot: --shots src/data/dec21/shots-cover.json (its meta is proxy-meta-cover.json).
import { existsSync, readdirSync } from "node:fs";

/** Removes `flag value` from args and returns the value. */
export const take = (args, flag, fallback) => {
  const i = args.indexOf(flag);
  return i >= 0 ? args.splice(i, 2)[1] : fallback;
};

export const shootPaths = (args) => {
  const shoot = take(args, "--shoot");
  if (!shoot) {
    console.error("Say which shoot: --shoot <name>, e.g. --shoot dec26");
    process.exit(1);
  }
  // the very first shoot keeps its data at the top of src/data and public/footage
  const flat = !existsSync(`src/data/${shoot}/shots.json`) && shoot === "dec17" && existsSync("src/data/shots.json");
  const data = flat ? "src/data" : `src/data/${shoot}`;
  const shots = take(args, "--shots", `${data}/shots.json`);
  if (!existsSync(shots)) {
    console.error(`No ${shots}`);
    process.exit(1);
  }
  const folder = readdirSync("..").find((d) => new RegExp(`^${shoot}_\\d{4}$`, "i").test(d));
  return {
    shoot,
    folder: folder ? `../${folder}` : null,
    shots,
    meta: shots.replace(/shots(-\w+)?\.json$/, "proxy-meta$1.json"),
    footage: flat ? "public/footage" : `public/footage/${shoot}`,
  };
};

/** Every entry of a shots.json that needs its own proxy. `panel` marks the 1080x640 ones. */
export const proxyList = (shots) => [
  // a shot with `stack: [...]` is a 2/3-panel block: only its panels get proxies
  ...[...(shots.reelA ?? []), ...(shots.vis ?? [])].flatMap((s) =>
    s.stack
      ? s.stack.map((x) => ({ ...x, panel: true }))
      : [s, ...(s.over ?? [])].flatMap((x) => (x.stack ? x.stack.map((y) => ({ ...y, panel: true })) : [{ ...x, panel: false }])),
  ),
  ...(shots.storyB ?? []).flat().map((s) => ({ ...s, panel: true })),
];

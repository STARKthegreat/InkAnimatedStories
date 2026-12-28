// Draws the small pictures on the site's buttons with the site's own code.
// node thumbs.mjs http://localhost:8123/film-maker/ /path/to/chromium      (needs playwright-core)
import { createRequire } from "module"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const [, , site, exe, from = process.cwd() + "/"] = process.argv, { chromium } = createRequire(from)("playwright-core"), out = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "thumbs");
fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ executablePath: exe }), p = await b.newPage(); await p.goto(site + "licences.html");
const shot = (kind, k) => p.evaluate(async ([kind, k]) => {
  const { draw, prepare, wardrobe, PLACES } = await import("./stage.js"), { drawFigure, loadClip, frameAt } = await import("./ink.js"), c = document.createElement("canvas"), x = c.getContext("2d"); let box;
  if (kind === "place") { c.width = 1080; c.height = 1920; const r = await prepare({ place: k, action: "run", framing: "wide" }); r.clip = { ...r.clip, lists: r.clip.lists.map(() => []) }; draw(x, { place: k, action: "talk", framing: "wide", camera: "still" }, r, 1, 3, 0, {}, null); box = [60, 430, 960, 960]; }
  else { c.width = 1300; c.height = 2100; x.translate(110, 110); const wide = ["walk", "run", "dance", "point"].includes(k), clip = await loadClip(`clips/${k}-${wide ? "wide" : "middle"}.bin`); const t = { walk: .15, run: .3, dance: .3, wave: .6, talk: .8, explain: .8, laugh: 1.1, point: 1.5 }[k] ?? 1.3; drawFigure(x, clip, frameAt(clip, t), 0, wardrobe({}), "rgba(17,7,20,.36)"); box = wide ? [150, 340, 1000, 1250] : [110, 330, 1080, 1350]; }
  const s = document.createElement("canvas"); s.width = 200; s.height = Math.round(200 * box[3] / box[2]); const y = s.getContext("2d"); y.imageSmoothingQuality = "high"; y.drawImage(c, ...box, 0, 0, s.width, s.height); return s.toDataURL("image/webp", .86);
}, [kind, k]);
for (const k of ["village", "town", "lake", "plain", "night", "home"]) fs.writeFileSync(`${out}/place-${k}.webp`, Buffer.from((await shot("place", k)).split(",")[1], "base64"));
for (const k of ["talk", "explain", "point", "wave", "laugh", "shock", "cry", "angry", "think", "walk", "run", "dance"]) if (fs.existsSync(path.join(out, "..", "clips", `${k}-wide.bin`))) fs.writeFileSync(`${out}/action-${k}.webp`, Buffer.from((await shot("action", k)).split(",")[1], "base64"));
await b.close(); console.log(fs.readdirSync(out).length, "pictures");

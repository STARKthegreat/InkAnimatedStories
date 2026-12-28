// Puts one moment of a film on a canvas: the painted place, her shadow, her, the caption, the finish.
import { W, H, loadClip, frameAt, drawFigure, shadowOf } from "./ink.js";
export { W, H };
export const FPS = 30;
const base = new URL(".", import.meta.url).href;

export const ACTIONS = {
  talk: { name: "Talks", mouth: 1 }, explain: { name: "Explains", mouth: 1 }, point: { name: "Points", mouth: 1, shift: { close: -115, middle: -90 } }, wave: { name: "Waves", mouth: 1, shift: { close: 105, middle: 40 } },
  laugh: { name: "Laughs" }, shock: { name: "Gets a shock" }, cry: { name: "Cries", mouth: 1 }, angry: { name: "Tells off", mouth: 1, shift: { close: -105 } },
  think: { name: "Thinks" }, walk: { name: "Walks", mouth: 1, speed: 9.1 }, run: { name: "Runs", speed: 21 }, dance: { name: "Dances" },
};
export const PLACES = { village: "Village", town: "Shops", lake: "Lakeside", plain: "Open plain", night: "Night", home: "Inside a hut" };
export const FRAMINGS = { wide: "Whole body", middle: "Knees up", close: "Waist up", face: "Face" };
const FACE = 1.75, drawn = f => f === "face" ? "close" : f;           // a face shot is the closest drawing, enlarged, with thinner pen lines
const DEPTH = { wide: 36, middle: 21.5, close: 15.2 };             // how far the camera stands from her

// ---------------------------------------------------------------- colours
export const PALETTE = {
  skin: "#7d4527", palm: "#c08a68", lipf: "#8a3a35", lipf_d: "#73302c", lip: "#8a3a35", lip_d: "#73302c", ink: "#100b10", dress: "#1f7a6c", dress2: "#f2b632", wrap: "#d9482b", wrap2: "#f6dfae", trim: "#7b2140",
  hair: "#1c1016", gold: "#e9ab35", eye: "#f6efe0", eye_d: "#cbb9a6", iris: "#3a1c12", white: "#f7f0e2", cream: "#f3e7cd", mouth: "#2a0d10", tooth: "#f3ead6", tongue: "#a8413c", drop: "#bfd9ec",
  dress_t: "#123f39", wrap_t: "#6b1f14", skin_t: "#3a1a10", cheek_t: "#5a2416", stone: "#8d8fa3", wood: "#8a5327",
};
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const css = c => `rgb(${c.map(v => Math.max(0, Math.min(255, Math.round(v)))).join()})`;
const mix = (a, b, t) => { const x = rgb(a), y = rgb(b); return "#" + x.map((v, i) => Math.round(v * (1 - t) + y[i] * t).toString(16).padStart(2, "0")).join(""); };
/** Everything that follows from the few colours people choose. */
export function wardrobe(look) {
  const p = { ...PALETTE, ...look };
  p.dress_t = mix(p.dress, "#0a0a14", .5); p.wrap_t = mix(p.wrap, "#1a0508", .55); p.skin_t = mix(p.skin, "#12060a", .6); p.cheek_t = mix(p.skin, "#200810", .45); p.palm = mix(p.skin, "#f0c8a8", .55); p.lipf = mix(p.skin, "#a02c3c", .55); p.lipf_d = mix(p.lipf, "#000000", .18);
  return p;
}
const graded = new Map();
function grade(colours, g) {
  const key = JSON.stringify([colours, g]); let m = graded.get(key);
  if (!m) { const known = { ...colours }; m = new Proxy({}, { get: (t, k) => t[k] ??= css(rgb(known[k] || k).map((v, i) => v * g[i])) }); if (graded.size > 40) graded.clear(); graded.set(key, m); }
  return m;
}

// ---------------------------------------------------------------- loading
const store = new Map();
function once(key, make) { if (!store.has(key)) { const p = make(); store.set(key, p); p.catch(() => store.delete(key)); } return store.get(key); }
const picture = name => once(name, async () => { const r = await fetch(base + "places/" + name); if (!r.ok) throw new Error(`Could not load ${name}`); return createImageBitmap(await r.blob()); });
const place = key => once("place:" + key, async () => { const r = await fetch(`${base}places/${key}.json`); if (!r.ok) throw new Error(`Could not load ${key}`); return r.json(); });
const clip = (name, thin = 1) => once(`clip:${name}:${thin}`, () => loadClip(`${base}clips/${name}.bin`, thin));
/** All a scene needs, ready to draw. */
export async function prepare(s) {
  const fr = drawn(s.framing), [p, c] = await Promise.all([place(s.place), clip(`${s.action}-${fr}`, s.framing === "face" ? .68 : 1)]), f = p.frames[fr];
  const [still, sky, ground, things, fire] = await Promise.all([f.still && picture(f.still), f.sky && picture(f.sky), f.ground && picture(f.ground), f.things && picture(f.things), s.place === "home" && fr !== "close" ? clip("fire-" + fr) : null]);
  return { p, f, clip: c, still, sky, ground, things, fire };
}

// ---------------------------------------------------------------- the camera
const ease = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
/** zoom, and a step to the side in units, over the length of a shot. */
function camera(s, t, dur) {
  const k = dur > 0 ? t / dur : 0, m = s.camera || "in"; let zoom = 1.03, x = 0;
  if (m === "in") zoom = 1.0 + .11 * ease(k * .9 + .05); else if (m === "out") zoom = 1.13 - .11 * ease(k * .9 + .05); else if (m === "side") { zoom = 1.06; x = (ease(k) - .5) * .034 * DEPTH[drawn(s.framing)] / (s.framing === "face" ? FACE : 1); }
  return { zoom, x, sx: 3.2 * Math.sin(t * 1.9) + 1.8 * Math.sin(t * 4.3 + 1), sy: 2.6 * Math.sin(t * 2.3 + 2) + 1.4 * Math.sin(t * 5.1) };   // a trace of handheld shake
}

// ---------------------------------------------------------------- places
const mk = (w, h) => { const c = document.createElement("canvas"); c.width = Math.round(w); c.height = Math.round(h); return c; };
let back, dim;
const mod = (a, n) => ((a % n) + n) % n;
/** The painting behind her, drawn small because it is soft anyway. at: how far the camera has travelled, in units. */
function scenery(r, at, t) {
  const f = r.f, k = f.k, w = Math.round((W + 2 * f.pad) * k), h = Math.round((H + f.top + f.bottom) * k); back ??= mk(w, h); if (back.width !== w || back.height !== h) { back.width = w; back.height = h; }
  const c = back.getContext("2d"), X = x => (x + f.pad) * k, Y = y => (y + f.top) * k; c.imageSmoothingEnabled = true;
  if (r.still) { const g = Math.max(-1, Math.min(1, at / 14)) * 60 * k; c.drawImage(r.still, -g * .5 - 8, 0, w + 16, h); return back; }
  const drift = Math.max(-40, Math.min(150, at * .9)); c.drawImage(r.sky, -(drift + 5) * k, 0);
  const G = r.ground, top = Math.round(Y(f.groundTop)), tile = G.width, rows = G.height, step = 3;
  for (let y = 0; y < rows; y += step) {
    const fy = f.groundTop + (y + step / 2) / k, sp = Math.max(0, fy - f.horizon) / f.up; let off = (at * sp + f.tile / 2) * k + (0 - f.pad) * k;
    if (f.wave && fy < f.wave) { const q = (fy - f.horizon) / (f.wave - f.horizon); off += (Math.sin(t * 1.9 + y * .55) + .7 * Math.sin(t * 1.1 - y * .31)) * (.6 + 3.2 * q) * k; }
    off = mod(off, tile); const hh = Math.min(step, rows - y), a = Math.min(tile - off, w); c.drawImage(G, off, y, a, hh, 0, top + y, a, hh); if (a < w) c.drawImage(G, 0, y, w - a, hh, a, top + y, w - a, hh);
  }
  if (r.things) for (const [u, v, iw, ih, x, z, dx, y] of f.items) {
    const P = f.period, q = mod(x - at + P / 2, P) - P / 2, px = W / 2 + dx + q * f.f / z; if (px > W + f.pad || px + iw / k < -f.pad) continue;
    c.drawImage(r.things, u, v, iw, ih, X(px), Y(y), iw, ih);
  }
  return back;
}
function birds(c, t, seed, horizon) {
  c.fillStyle = "rgba(30,18,34,.72)";
  for (let i = 0; i < 5; i++) {
    const x = ((t * 46 + seed * 311 + i * 47 + (i % 2) * 26) % 1500) - 200, y = horizon - 560 + seed * 23 % 90 + i * 21 - (i % 2) * 34 + 9 * Math.sin(t * .8 + i), f = Math.sin(t * 9 + i * 1.7), s = 17 - i;
    c.beginPath(); c.moveTo(x - s, y - f * 8); c.quadraticCurveTo(x - s * .4, y - 7 - f * 2, x, y); c.quadraticCurveTo(x + s * .4, y - 7 - f * 2, x + s, y - f * 8); c.quadraticCurveTo(x + s * .4, y - 2, x, y + 4); c.quadraticCurveTo(x - s * .4, y - 2, x - s, y - f * 8); c.fill();
  }
}
function dust(c, t, u, flip) {
  for (let i = 0; i < 6; i++) { const a = mod(t * 1.5 - i / 6, 1), x = W / 2 - (30 + 230 * a) * flip, y = 1500 - 40 * a - (i % 3) * 8, r = 26 + 70 * a, g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(240,196,150,${.34 * (1 - a)})`); g.addColorStop(1, "rgba(240,196,150,0)"); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
}

// ---------------------------------------------------------------- finish and captions
const veil = new Map();
/** Darker corners and paper grain, drawn once per canvas size. */
function finish(c) {
  const w = c.canvas.width, h = c.canvas.height; let v = veil.get(w);
  if (!v) {
    const edge = mk(W / 6, H / 6), e = edge.getContext("2d"), im = e.createImageData(edge.width, edge.height), grain = mk(360, 640), g = grain.getContext("2d"), n = g.createImageData(360, 640); let s = 7;
    for (let y = 0, i = 0; y < edge.height; y++) for (let x = 0; x < edge.width; x++, i += 4) { const r = Math.hypot((x * 6 - W / 2) / (W * .72), (y * 6 - H / 2) / (H * .66)); im.data[i + 3] = 255 * .20 * Math.min(1, Math.max(0, r - .5)) ** 1.5; }
    for (let i = 0; i < n.data.length; i += 4) { s = (s * 16807) % 2147483647; const q = s / 2147483647 - .5; n.data[i] = n.data[i + 1] = n.data[i + 2] = q > 0 ? 255 : 0; n.data[i + 3] = Math.abs(q) * 21; }
    e.putImageData(im, 0, 0); g.putImageData(n, 0, 0); v = mk(w, h); const o = v.getContext("2d"); o.drawImage(edge, 0, 0, w, h); o.drawImage(grain, 0, 0, 540, 960, 0, 0, w, h); o.drawImage(grain, 0, 0, w, h); veil.set(w, v);
  }
  c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingEnabled = false; c.drawImage(v, 0, 0); c.imageSmoothingEnabled = true; c.setTransform(w / W, 0, 0, w / W, 0, 0);
}
export const CAPTION = { wide: 1640, middle: 1560, close: 1520, face: 1500 };
export function caption(c, text, age, y) {
  if (!text || age < 0) return; const k = Math.min(1, age * FPS / 3 + .34), s = .82 + .18 * (1 - (1 - k) ** 2) + .04 * Math.sin(k * Math.PI);
  c.save(); c.translate(W / 2, y); c.font = "700 84px Fredoka, 'Baloo 2', 'Arial Rounded MT Bold', sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; const w = c.measureText(text).width, fit = Math.min(1, 980 / (w + 20)); c.scale(s * fit, s * fit); c.globalAlpha = k; c.lineJoin = "round"; c.lineWidth = 20;
  c.fillStyle = c.strokeStyle = "rgba(23,11,8,.67)"; c.strokeText(text, 5, 7); c.fillStyle = c.strokeStyle = "#170b08"; c.strokeText(text, 0, 0); c.fillStyle = "#ffe21a"; c.fillText(text, 0, 0); c.restore();
}

// ---------------------------------------------------------------- one frame of a scene
/** s: the scene; r: from prepare(); t: seconds since its cut; dur: its length; mouth: 0..3; words: {text, age} or null. */
export function draw(c, s, r, t, dur, mouth, look, words) {
  const cam = camera(s, t, dur), a = ACTIONS[s.action], flip = s.flip ? -1 : 1, at = cam.x + (a.speed || 0) * t * flip * (r.still ? .35 : 1), g = r.p.grade, d = DEPTH[drawn(s.framing)], face = s.framing === "face", ppu = r.f.f ? r.f.f / d : 2317.6 / d;
  const Q = c.canvas.width / W, T = (z, x, y) => c.setTransform(z * Q, 0, 0, z * Q, x * Q, y * Q); T(1, 0, 0); c.globalAlpha = 1; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = Q < 1 ? "medium" : "high";
  const z = cam.zoom * (face ? FACE : 1), cy = s.framing === "close" ? 840 : 960;
  if (face) { const [ex, y] = r.clip.look[frameAt(r.clip, t)], room = W / 2 + r.f.pad - W / 2 / z - 20, x = W / 2 + flip * Math.max(-room, Math.min(room, (ex - W / 2) * .8)); T(z, W / 2 - z * x + cam.sx, 760 - z * y + cam.sy); } else T(z, W / 2 * (1 - z) + cam.sx + flip * (a.shift?.[s.framing] || 0), cy * (1 - z) + cam.sy);
  const f = r.f, b = scenery(r, at + (r.still ? 0 : 6), t); c.drawImage(b, -f.pad, -f.top, W + 2 * f.pad, H + f.top + f.bottom);
  if (!r.still && s.place !== "night") birds(c, t + 3, s.seed || 1, f.horizon);
  if (r.fire) { const i = frameAt(r.fire, t); c.save(); c.translate(-cam.x * ppu * .8, 0); drawFigure(c, r.fire, i, 0, wardrobe({}), "rgba(17,7,20,.36)"); c.restore(); }
  const i = frameAt(r.clip, t), colours = grade(wardrobe(look), g);
  c.save(); c.translate(-cam.x * ppu, 0); if (flip < 0) { c.translate(W, 0); c.scale(-1, 1); }
  const sh = shadowOf(r.clip, i);
  if (sh) { dim ??= mk(Math.round((W + 220) / 5), Math.round(H / 5)); const e = dim.getContext("2d"); e.setTransform(1, 0, 0, 1, 0, 0); e.clearRect(0, 0, dim.width, dim.height); e.setTransform(.2, 0, 0, .2, 22, 0); e.fillStyle = r.p.shadow; e.fill(sh, "evenodd"); c.globalAlpha = s.place === "home" ? .42 : .55; c.drawImage(dim, -110, 0, W + 220, H); c.globalAlpha = 1; }
  drawFigure(c, r.clip, i, a.mouth ? mouth : 0, colours, "rgba(17,7,20,.36)"); c.restore();
  if (s.action === "run" && s.framing === "wide" && !r.still) dust(c, t, 0, flip);
  T(1, 0, 0);
  if (s.place === "home") { c.globalCompositeOperation = "soft-light"; c.fillStyle = `rgba(255,150,60,${.16 + .05 * Math.sin(t * 17) + .04 * Math.sin(t * 29 + 1)})`; c.fillRect(0, 0, W, H); c.globalCompositeOperation = "source-over"; }
  finish(c); if (words) caption(c, words.text, words.age, CAPTION[s.framing]);
}
/** A whip pan: the picture smeared sideways, as if the camera swung. */
let small, streak; export function whip(c, canvas, amount) {
  const w = W / 4, h = H / 4, n = 24; small ??= mk(w, h); streak ??= mk(w, h); const a = small.getContext("2d"), b = streak.getContext("2d"), reach = amount * 1.6; a.imageSmoothingEnabled = true; a.drawImage(canvas, 0, 0, w, h);
  for (let i = 0; i < n; i++) { const x = ((i + .5) / n - .5) * reach; b.globalAlpha = 1 / (i + 1); b.drawImage(small, x, 0); if (x > 0) b.drawImage(small, 0, 0, 1, h, 0, 0, x, h); else b.drawImage(small, w - 1, 0, 1, h, w + x, 0, -x, h); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(streak, 0, 0, canvas.width, canvas.height);
}

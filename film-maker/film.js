// The film as a whole: voices, captions and times, and turning it into an MP4.
import { W, H, FPS, ACTIONS, prepare, draw, whip } from "./stage.js";
export const RATE = 48000;

// ---------------------------------------------------------------- voices
/** What the site needs to know about a recording: where the talking starts and ends, and how loud it is at each film frame. */
export function listen(buffer) {
  const n = buffer.length, r = buffer.sampleRate, ch = [...Array(buffer.numberOfChannels).keys()].map(i => buffer.getChannelData(i)), hop = r / FPS, rms = new Float32Array(Math.max(1, Math.ceil(n / hop)));
  for (let f = 0; f < rms.length; f++) { let s = 0, m = 0; const b = Math.min(n, Math.floor((f + 1) * hop)); for (let i = Math.floor(f * hop); i < b; i += 2) { let v = 0; for (const c of ch) v += c[i]; v /= ch.length; s += v * v; m++; } rms[f] = Math.sqrt(s / Math.max(1, m)); }
  const sorted = [...rms].sort((a, b) => a - b), peak = sorted[Math.floor(sorted.length * .95)] || 0, floor = sorted[Math.floor(sorted.length * .1)] || 0;
  const lo = Math.min(peak * .5, floor * 1.6 + peak * .035), loud = Array.from(rms, v => Math.max(0, Math.min(1, (v - lo) / (peak - lo + 1e-9)))), on = loud.map(v => v > .06);
  let a = on.indexOf(true), b = on.lastIndexOf(true); if (peak < .002 || a < 0) return { silent: true, from: 0, to: buffer.duration, loud: loud.fill(0), gain: 1 };
  let max = 0; for (const c of ch) for (let i = 0; i < n; i += 3) max = Math.max(max, Math.abs(c[i]));
  return { silent: false, from: Math.max(0, a / FPS - .12), to: Math.min(buffer.duration, (b + 1) / FPS + .18), loud, gain: Math.min(6, .92 / (max || 1), .16 / peak) };       // quiet recordings are lifted
}
const vowels = w => Math.max(1, (w.toLowerCase().match(/[aeiouyàáâãäåèéêëìíîïòóôõöùúûüĩũ]+/g) || []).length);
/** One to three words at a time, never across a full stop or a comma. */
export function chunks(text) {
  const words = (text || "").trim().split(/\s+/).filter(Boolean), out = []; let cur = [];
  words.forEach((w, i) => { cur.push(w); const next = words[i + 1] || ""; if (/[.,:;?!…]["'”’)]*$/.test(w) || cur.length === 3 || (cur.length === 2 && next.length > 6) || cur.join(" ").length > 17) { out.push(cur); cur = []; } });
  if (cur.length) out.push(cur);
  return out.map(c => ({ text: c.join(" ").replace(/[,:;]["'”’)]*$/, ""), beats: c.reduce((s, w) => s + vowels(w) + .35, 0), stop: /[.,:;?!…]["'”’)]*$/.test(c.at(-1)) }));
}
const LEAD = .15, TAIL = .40;
/** Length of a scene, and when each caption comes in. Captions are spread over the parts where somebody is talking, by how long the words are. */
export function timing(s, voice) {
  const c = chunks(s.text), total = c.reduce((a, x) => a + x.beats, 0) || 1;
  if (!voice) { const dur = s.length || Math.max(2, c.length * .92 + .6), span = Math.min(dur - .3, c.length * 1.15); let b = 0; return { dur, captions: c.map(x => { const at = .1 + span * b / total; b += x.beats; return { text: x.text, at, to: Math.min(dur, .1 + span * b / total + (b >= total - 1e-6 ? .6 : 0)) }; }) }; }
  const i = voice.info, len = i.to - i.from, dur = LEAD + len + TAIL, a = Math.floor(i.from * FPS), b = Math.ceil(i.to * FPS), sum = [0];
  for (let f = a; f < b; f++) { let v = 0; for (let k = -2; k <= 2; k++) v = Math.max(v, i.loud[f + k] || 0); sum.push(sum.at(-1) + (i.silent || v > .10 ? 1 : .04)); }
  // after a full stop or comma, the next words start where the voice starts again; the rest are spread between those points
  const pauses = []; for (let f = a + 1, quiet = 0; f < b; f++) { if ((i.loud[f] || 0) < .10) quiet++; else { if (quiet >= 3) pauses.push([f - a, quiet]); quiet = 0; } }
  const pins = [[0, 0]], N = sum.length - 1; let k = 0;
  c.forEach((x, j) => {
    k += x.beats; if (!x.stop || j === c.length - 1 || i.silent) return; const [k0, f0] = pins.at(-1), goal = sum[f0] + (k - k0) / (total - k0) * (sum[N] - sum[f0]); let g = f0; while (g < N && sum[g + 1] < goal) g++;
    const near = pauses.filter(([f]) => f > f0 + 5 && Math.abs(f - g) < .9 * FPS).map(([f, q]) => [f, Math.abs(f - g) - 1.5 * Math.min(q, 12)]).sort((p, q) => p[1] - q[1])[0]; if (near) pins.push([k, near[0]]);
  });
  pins.push([total, N]); const when = q => { let j = 0; while (j < pins.length - 2 && q >= pins[j + 1][0] - 1e-6) j++; const [k0, f0] = pins[j], [k1, f1] = pins[j + 1], goal = sum[f0] + (q - k0) / (k1 - k0) * (sum[f1] - sum[f0]); let f = f0; while (f < f1 && sum[f + 1] < goal) f++; return LEAD + f / FPS; }; k = 0;
  const captions = c.map(x => { const at = when(k); k += x.beats; return { text: x.text, at: Math.max(0, at), to: 0 }; }); captions.forEach((x, j) => x.to = j + 1 < captions.length ? captions[j + 1].at : dur); return { dur, captions };
}

// ---------------------------------------------------------------- the film on a timeline
/** film.scenes with their times. voices: Map of scene id -> {buffer, info}. */
export function timeline(film, voices) {
  let at = 0; const shots = film.scenes.map((s, n) => { const v = voices.get(s.id), t = timing(s, v), d = Math.round(t.dur * FPS) / FPS, o = { s: { ...s, seed: n + 1 }, n, at, dur: d, captions: t.captions, voice: v }; at = Math.round((at + d) * FPS) / FPS; return o; });
  return { shots, dur: at };
}
const shotAt = (tl, T) => tl.shots.find(x => T < x.at + x.dur - 1e-6) || tl.shots.at(-1);
/** 0 shut .. 3 wide, from how loud the voice is just now. */
function mouthAt(x, t) {
  if (x.s.speaks === false || !ACTIONS[x.s.action].mouth || !x.voice || x.voice.info.silent) return 0;
  const f = (t - LEAD + x.voice.info.from) * FPS, l = x.voice.info.loud, v = .25 * (l[Math.round(f) - 1] || 0) + .6 * (l[Math.round(f)] || 0) + .15 * (l[Math.round(f) + 1] || 0); return v < .10 ? 0 : v < .34 ? 1 : v < .68 ? 2 : 3;
}
export async function ready(tl) { for (const x of tl.shots) x.r = await prepare(x.s); return tl; }
/** Draws film time T. Every shot needs its .r from ready(). */
export function paint(ctx, tl, T, look) {
  const x = shotAt(tl, T); if (!x?.r) return; const t = Math.max(0, T - x.at), cap = x.s.captions === false ? null : x.captions.find(c => t >= c.at && t < c.to);
  const next = tl.shots[x.n + 1], left = Math.round((x.at + x.dur - T) * FPS), f = Math.round(t * FPS), smear = x.n && x.s.cut === "whip" && f < 3 ? [190, 100, 40][f] : next?.s.cut === "whip" && left <= 2 ? { 2: 70, 1: 170 }[left] : 0;
  draw(ctx, x.s, x.r, t, x.dur, mouthAt(x, t), look, cap && !smear ? { text: cap.text, age: t - cap.at } : null); if (smear) whip(ctx, ctx.canvas, smear);
}
/** Plays or records every voice at its place. */
export function schedule(ac, out, tl, from = 0, when = 0) {
  return tl.shots.filter(x => x.voice).map(x => {
    const i = x.voice.info, start = x.at + LEAD - from, skip = Math.max(0, -start), n = ac.createBufferSource(), g = ac.createGain(); if (skip >= i.to - i.from) return null;
    n.buffer = x.voice.buffer; g.gain.value = i.gain; n.connect(g).connect(out); n.start(when + Math.max(0, start), i.from + skip, i.to - i.from - skip); return n;
  }).filter(Boolean);
}
/** Evens out the voices, for listening and for the video alike. */
export function mixer(ac) { const c = ac.createDynamicsCompressor(), g = ac.createGain(); c.threshold.value = -14; c.ratio.value = 3; g.gain.value = 1.35; c.connect(g).connect(ac.destination); return c; }
export async function mixdown(tl) {
  const n = Math.max(1, Math.ceil(tl.dur * RATE)), ac = new OfflineAudioContext(2, n, RATE), c = mixer(ac); schedule(ac, c, tl); return ac.startRendering();
}

// ---------------------------------------------------------------- making the MP4
let mb; async function tools() { return mb ??= (async () => { const m = await import("mediabunny"); return m; })(); }
const VIDEO = [["avc", "H.264"], ["hevc", "H.265"], ["vp9", "VP9"], ["av1", "AV1"]];
/** Can this browser make a video at all? */
export function supported() { return "VideoEncoder" in window; }
/** step(done 0..1) is called as it goes. Returns {blob, codec, audio}. */
export async function render(film, voices, look, step, stopped = () => false) {
  if (!supported()) throw new Error("no-encoder");
  const m = await tools(), tl = await ready(timeline(film, voices)), canvas = document.createElement("canvas"); canvas.width = W; canvas.height = H; const ctx = canvas.getContext("2d", { alpha: false }), sound = tl.shots.some(x => x.voice), bitrate = 6e6;
  let codec = null; for (const [c] of VIDEO) if (await m.canEncodeVideo(c, { width: W, height: H, bitrate })) { codec = c; break; } if (!codec) throw new Error("no-encoder");
  const target = new m.BufferTarget(), out = new m.Output({ format: new m.Mp4OutputFormat({ fastStart: "in-memory" }), target }), pic = new m.CanvasSource(canvas, { codec, bitrate, keyFrameInterval: 2, latencyMode: "quality" }); out.addVideoTrack(pic, { frameRate: FPS });
  let voice = null, audio = null;
  if (sound) { if (!(await m.canEncodeAudio("aac", { numberOfChannels: 2, sampleRate: RATE, bitrate: 160000 }))) (await import("@mediabunny/aac-encoder")).registerAacEncoder(); audio = "aac"; voice = new m.AudioBufferSource({ codec: "aac", bitrate: 160000 }); out.addAudioTrack(voice); }
  try {
    await out.start(); if (voice) { await voice.add(await mixdown(tl)); voice.close(); }
    const frames = Math.round(tl.dur * FPS);
    for (let f = 0; f < frames; f++) { if (stopped()) { await out.cancel(); return null; } paint(ctx, tl, f / FPS, look); await pic.add(f / FPS, 1 / FPS); if (f % 3 === 0) { step((f + 1) / frames); await new Promise(r => setTimeout(r)); } }
    await out.finalize(); step(1); return { blob: new Blob([target.buffer], { type: "video/mp4" }), codec, audio, dur: tl.dur, frames };
  } catch (e) { try { await out.cancel(); } catch {} throw e; }
}

// The page: choosing, recording, playing, saving.
import { W, H, FPS, ACTIONS, PLACES, FRAMINGS } from "./stage.js";
import { listen, timeline, timing, ready, paint, schedule, mixer, render, supported } from "./film.js";

const $ = id => document.getElementById(id), el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const uid = () => Math.random().toString(36).slice(2, 10), clock = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
const scene = (o = {}) => ({ id: uid(), place: "village", action: "talk", framing: "middle", flip: false, camera: "in", cut: "cut", text: "", captions: true, speaks: true, length: 0, ...o });
const sample = () => ({ look: {}, scenes: [
  scene({ action: "wave", framing: "close", text: "Hello! I am Mama Tausi." }),
  scene({ place: "town", action: "walk", framing: "wide", camera: "still", cut: "whip", text: "This morning I went to buy sugar." }),
  scene({ place: "town", action: "shock", framing: "face", text: "The price had doubled!" }),
  scene({ place: "lake", action: "think", framing: "close", camera: "side", text: "So I learned to drink my tea without it." }),
  scene({ place: "night", action: "dance", framing: "wide", camera: "out", cut: "whip", text: "Now I am the sweet one." })] });

let film = sample(), chosen = film.scenes[0].id, tl = null, voices = new Map(), ac = null;
const now = () => film.scenes.find(s => s.id === chosen) || film.scenes[0], shotOf = id => tl.shots.find(x => x.s.id === id);

// ---------------------------------------------------------------- keeping the film between visits
const db = new Promise(res => { let r; try { r = indexedDB.open("inked-film-maker", 1); } catch { return res(null); } r.onupgradeneeded = () => { r.result.createObjectStore("film"); r.result.createObjectStore("voice"); }; r.onsuccess = () => res(r.result); r.onerror = () => res(null); });
const ask = async (store, mode, f) => { const d = await db; if (!d) return; return new Promise((res) => { try { const t = d.transaction(store, mode), q = f(t.objectStore(store)); t.oncomplete = () => res(q?.result); t.onerror = t.onabort = () => res(undefined); } catch { res(undefined); } }); };
let saving; const save = () => { clearTimeout(saving); saving = setTimeout(() => ask("film", "readwrite", s => s.put(JSON.parse(JSON.stringify(film)), "now")), 400); };
const audio = () => ac ??= new (window.AudioContext || window.webkitAudioContext)();
async function takeIn(id, blob, keep = true) {
  const b = await audio().decodeAudioData(await blob.arrayBuffer()); voices.set(id, { buffer: b, info: listen(b), blob });
  if (keep) ask("voice", "readwrite", s => s.put(blob, id));
}

// ---------------------------------------------------------------- playing
const screen_ = $("screen"), sx = screen_.getContext("2d", { alpha: false }); let T = 0, playing = null, turn = 0, stale = false;
const wait = on => { $("wait").hidden = !on; };
/** Works out the times again, fetches what is missing and shows the picture. */
async function refresh(at = null) {
  const my = ++turn; tl = timeline(film, voices); if (at !== null) T = at; T = Math.max(0, Math.min(T, tl.dur - 1 / FPS)); times();
  const slow = setTimeout(() => my === turn && wait(true), 250);
  try { const x = tl.shots.find(q => T < q.at + q.dur - 1e-6) || tl.shots.at(-1), one = { ...tl, shots: [x] }; await ready(one); if (my !== turn) return; show(); await ready(tl); if (my !== turn) return; cards(); wait(false); $("wait").textContent = "Fetching the drawings"; }
  catch (e) { console.error(e); if (my === turn) { $("wait").textContent = "The drawings didn't load. Check your connection, then tap the scene again."; $("wait").hidden = false; } }
  finally { clearTimeout(slow); if (my === turn && !$("wait").textContent.startsWith("The")) wait(false); }
}
function show() { paint(sx, tl, T, film.look); times(); }
function times() { $("clock").textContent = `${clock(T)} / ${clock(tl.dur)}`; $("seek").value = Math.round(T / tl.dur * 1000); $("seek").setAttribute("aria-valuetext", `${T.toFixed(1)} seconds`); }
function halt() { if (!playing) return; playing.nodes.forEach(n => { try { n.stop(); } catch {} }); cancelAnimationFrame(playing.raf); playing = null; document.body.classList.remove("playing"); $("play").setAttribute("aria-label", "Play the film"); }
async function play(from = T, until = null) {
  halt(); const a = audio(); if (a.state !== "running") await a.resume().catch(() => {}); await ready(tl); if (from >= tl.dur - .1) from = 0;
  const bus = mixer(a), t0 = a.currentTime + .06, nodes = schedule(a, bus, tl, from, t0), end = until ?? tl.dur, w0 = performance.now() + 60, me = playing = { nodes, raf: 0 };
  document.body.classList.add("playing"); $("play").setAttribute("aria-label", "Pause the film");
  const tick = () => {
    if (playing !== me) return; const run = a.state === "running" ? a.currentTime - t0 : (performance.now() - w0) / 1000; T = Math.max(from, from + run);
    if (T >= end) { halt(); T = until === null ? 0 : from; show(); follow(); return; }
    T = Math.floor(T * FPS) / FPS; show(); follow(); me.raf = requestAnimationFrame(tick);
  }; tick();
}
/** The scene being shown is the scene being edited. */
function follow() { const x = tl.shots.find(q => T < q.at + q.dur - 1e-6) || tl.shots.at(-1); if (x && x.s.id !== chosen && !recording) { chosen = x.s.id; form(); } }
$("play").onclick = screen_.onclick = () => playing ? (halt(), show()) : play();
$("seek").oninput = e => { halt(); T = Math.min(tl.dur - 1 / FPS, e.target.value / 1000 * tl.dur); show(); follow(); };

// ---------------------------------------------------------------- the scene strip
function cards() {
  const ol = $("strip"); while (ol.children.length > film.scenes.length) ol.lastChild.remove();
  film.scenes.forEach((s, i) => {
    let li = ol.children[i]; if (!li) { li = el("li", {}, el("button", { className: "card" }, el("canvas", { width: 108, height: 192 }), el("small"), el("em"))); ol.append(li); }
    const b = li.firstChild, x = shotOf(s.id), key = JSON.stringify([s.place, s.action, s.framing, s.flip, film.look]); b.dataset.id = s.id; b.children[1].textContent = i + 1; b.children[2].hidden = !voices.has(s.id); b.setAttribute("aria-current", s.id === chosen); b.setAttribute("aria-label", `Scene ${i + 1}: ${ACTIONS[s.action].name}, ${PLACES[s.place]}${voices.has(s.id) ? ", has a voice" : ""}`);
    if (x?.r && b.dataset.key !== key) { b.dataset.key = key; paint(b.firstChild.getContext("2d", { alpha: false }), { ...tl, shots: [{ ...x, at: 0, n: 0, captions: [], s: { ...x.s, cut: "cut" } }] }, Math.min(x.dur - .05, 1.2), film.look); }
  });
}
$("strip").onclick = e => { const b = e.target.closest(".card"); if (b) pick(b.dataset.id); };
function pick(id) { halt(); if (recording) stopRecording(); chosen = id; const x = shotOf(id); form(); cards(); refresh(x.at + Math.min(.9, x.dur / 2)); $("strip").querySelector("[aria-current=true]")?.scrollIntoView({ block: "nearest", inline: "nearest" }); }
function changed(where = "stay") { halt(); tl = timeline(film, voices); const x = shotOf(chosen); save(); form(); cards(); refresh(where === "start" ? x.at : x.at + Math.min(.9, x.dur / 2)); }
$("add").onclick = () => { const s = now(), n = scene({ place: s.place, framing: { wide: "middle", middle: "close", close: "face", face: "wide" }[s.framing], flip: s.flip }); film.scenes.splice(film.scenes.indexOf(s) + 1, 0, n); chosen = n.id; changed(); requestAnimationFrame(() => $("strip").querySelector("[aria-current=true]")?.scrollIntoView({ inline: "center", block: "nearest" })); };
const shift = d => { const i = film.scenes.indexOf(now()), j = i + d; if (j < 0 || j >= film.scenes.length) return; [film.scenes[i], film.scenes[j]] = [film.scenes[j], film.scenes[i]]; changed(); };
$("left").onclick = () => shift(-1); $("right").onclick = () => shift(1);
$("copy").onclick = () => { const s = now(), n = { ...s, id: uid() }, v = voices.get(s.id); film.scenes.splice(film.scenes.indexOf(s) + 1, 0, n); if (v) { voices.set(n.id, v); ask("voice", "readwrite", q => q.put(v.blob, n.id)); } chosen = n.id; changed(); };
$("drop").onclick = () => {
  if (film.scenes.length < 2) return; const s = now(), i = film.scenes.indexOf(s); film.scenes.splice(i, 1); chosen = film.scenes[Math.min(i, film.scenes.length - 1)].id; changed();
  toast(`Scene ${i + 1} removed`, "Undo", () => { film.scenes.splice(i, 0, s); chosen = s.id; changed(); });
};
let toasting; function toast(text, action, f) { const t = $("toast"), [a, b] = t.children; a.textContent = text; b.hidden = !action; b.textContent = action || ""; b.onclick = () => { t.hidden = true; f(); }; t.hidden = false; clearTimeout(toasting); toasting = setTimeout(() => t.hidden = true, 7000); }

// ---------------------------------------------------------------- the editor
function tiles(box, names, folder, key) { for (const [k, v] of Object.entries(names)) { const b = el("button", { className: "tile", type: "button" }, el("span", { textContent: v.name || v })); b.dataset.k = k; b.style.backgroundImage = `url(thumbs/${folder}-${k}.webp)`; b.onclick = () => { now()[key] = k; changed(); }; $(box).append(b); } }
function seg(box, names, key, cast = x => x) { for (const [k, v] of Object.entries(names)) { const b = el("button", { type: "button", textContent: v }); b.dataset.k = k; b.onclick = () => { now()[key] = cast(k); changed(key === "cut" ? "start" : "stay"); }; $(box).append(b); } }
tiles("actions", ACTIONS, "action", "action"); tiles("places", PLACES, "place", "place"); seg("framing", FRAMINGS, "framing"); seg("flip", { false: "As drawn", true: "Turned round" }, "flip", k => k === "true");
seg("camera", { in: "Moves in", out: "Moves out", side: "Slides past", still: "Stays put" }, "camera"); seg("cut", { cut: "Straight cut", whip: "Whip across" }, "cut");
const LOOKS = {
  "Dress": ["dress", ["#1f7a6c", "#2f56a6", "#c22a24", "#6b3a86", "#e08a2c", "#3b3f4c"]], "Dress spots": ["dress2", ["#f2b632", "#f6dfae", "#e8663c", "#8fd0c4", "#e58ab0", "#1c1016"]],
  "Headwrap": ["wrap", ["#d9482b", "#f2b632", "#2f56a6", "#1f7a6c", "#a8326e", "#f3e7cd"]], "Wrap stripes": ["wrap2", ["#f6dfae", "#1d3566", "#e9ab35", "#7b2140", "#8fd0c4", "#1c1016"]], "Skin": ["skin", ["#7d4527", "#5b3020", "#96562f", "#b06d42"]] };
const DEFAULT = { dress: "#1f7a6c", dress2: "#f2b632", wrap: "#d9482b", wrap2: "#f6dfae", skin: "#7d4527" };
for (const [name, [key, cols]] of Object.entries(LOOKS)) $("look").append(el("div", { className: "swatch-row", role: "group", ariaLabel: name }, el("b", { textContent: name }), ...cols.map((c, i) => { const b = el("button", { className: "swatch", type: "button", ariaLabel: `${name}, colour ${i + 1}` }); b.style.background = c; b.dataset.key = key; b.dataset.c = c; b.onclick = () => { film.look[key] = c; changed(); }; return b; })));
const mark = (box, v) => { for (const b of $(box).children) b.setAttribute("aria-pressed", b.dataset.k === String(v)); };
function form() {
  const s = now(), i = film.scenes.indexOf(s), v = voices.get(s.id), a = ACTIONS[s.action]; $("which").textContent = `Scene ${i + 1} of ${film.scenes.length}`; $("left").disabled = i === 0; $("right").disabled = i === film.scenes.length - 1; $("drop").disabled = film.scenes.length < 2;
  mark("actions", s.action); mark("places", s.place); mark("framing", s.framing); mark("flip", s.flip); mark("camera", s.camera); mark("cut", s.cut); if ($("text").value !== s.text) $("text").value = s.text; $("captions").checked = s.captions !== false; $("speaks").checked = s.speaks !== false && !!a.mouth; $("speaks").disabled = !a.mouth; $("speaks").parentElement.style.opacity = a.mouth ? 1 : .55;
  $("speaks").parentElement.lastChild.textContent = a.mouth ? " She says it: her mouth moves with your voice" : ` Her mouth can't follow a voice while she ${{ laugh: "laughs", shock: "gets a shock", think: "thinks", run: "runs", dance: "dances" }[s.action]}`;
  for (const b of document.querySelectorAll(".swatch")) b.setAttribute("aria-pressed", (film.look[b.dataset.key] || DEFAULT[b.dataset.key]) === b.dataset.c);
  $("length-set").hidden = !!v; const d = timing(s, v).dur; $("length").value = d; $("length-out").textContent = `${d.toFixed(1)} s`; for (const c of $("strip").querySelectorAll(".card")) c.setAttribute("aria-current", c.dataset.id === chosen); if (!recording) voiceForm();
}
let typing; $("text").oninput = e => { now().text = e.target.value; clearTimeout(typing); typing = setTimeout(() => { halt(); tl = timeline(film, voices); save(); const x = shotOf(chosen), c = x.captions.at(-1); refresh(c ? Math.min(x.at + x.dur - .1, x.at + c.at + .2) : x.at + .5); $("length-out").textContent = `${x.dur.toFixed(1)} s`; $("length").value = x.dur; }, 350); };
$("captions").onchange = e => { now().captions = e.target.checked; changed(); }; $("speaks").onchange = e => { now().speaks = e.target.checked; changed(); };
$("length").oninput = e => { now().length = +e.target.value; $("length-out").textContent = `${(+e.target.value).toFixed(1)} s`; }; $("length").onchange = () => changed();

// ---------------------------------------------------------------- the voice
let recording = null;
function voiceForm() {
  const v = voices.get(chosen); $("rec").classList.remove("on"); $("rec").lastChild.textContent = v ? "Record again" : "Record"; $("hear").hidden = $("mute").hidden = $("wave").hidden = !v;
  $("voice-note").textContent = !v ? "" : v.info.silent ? "This recording is silent. Check your microphone and record again." : `${(v.info.to - v.info.from).toFixed(1)} seconds. The scene is as long as your voice.`; if (v) wave(v);
}
function wave(v) { const c = $("wave"), x = c.getContext("2d"), l = v.info.loud, n = 80; x.clearRect(0, 0, c.width, c.height); for (let i = 0; i < n; i++) { const t = i / n * v.buffer.duration, h = 4 + 78 * (l[Math.floor(i / n * l.length)] || 0); x.fillStyle = t >= v.info.from - .05 && t <= v.info.to ? "#1c1014" : "#b59f74"; x.fillRect(i * 8 + 2, (96 - h) / 2, 5, h); } }
async function record() {
  halt(); let stream; try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); }
  catch (e) { $("voice-note").textContent = e.name === "NotFoundError" ? "No microphone was found. You can use a sound file instead." : "The browser didn't get to use the microphone. Allow it in the address bar, or use a sound file instead."; return; }
  const a = audio(); await a.resume().catch(() => {}); const type = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus"].find(t => window.MediaRecorder?.isTypeSupported(t)), mr = new MediaRecorder(stream, type ? { mimeType: type } : {}), bits = [], id = chosen, an = a.createAnalyser(), src = a.createMediaStreamSource(stream), buf = new Float32Array(512); an.fftSize = 512; src.connect(an);
  const t0 = performance.now(), c = $("wave"), x = c.getContext("2d"), hist = []; c.hidden = false; $("hear").hidden = $("mute").hidden = true; $("rec").classList.add("on"); $("rec").lastChild.textContent = "Stop";
  recording = { stop: () => mr.state !== "inactive" && mr.stop() }; mr.ondataavailable = e => e.data.size && bits.push(e.data);
  const tick = () => { if (!recording) return; an.getFloatTimeDomainData(buf); let s = 0; for (const v of buf) s += v * v; hist.push(Math.sqrt(s / buf.length)); if (hist.length > 80) hist.shift(); x.clearRect(0, 0, 640, 96); hist.forEach((v, i) => { const h = 4 + Math.min(80, v * 420); x.fillStyle = "#c93c20"; x.fillRect(i * 8 + 2, (96 - h) / 2, 5, h); }); const t = (performance.now() - t0) / 1000; $("voice-note").textContent = `Recording: ${t.toFixed(1)} seconds`; if (t > 60) recording.stop(); recording && (recording.raf = setTimeout(tick, 50)); };
  mr.onstop = async () => { clearTimeout(recording?.raf); recording = null; stream.getTracks().forEach(t => t.stop()); src.disconnect(); if (!bits.length) return form(); try { await takeIn(id, new Blob(bits, { type: mr.mimeType })); if (id === chosen) changed("start"); else { save(); refresh(); } } catch (e) { console.error(e); form(); $("voice-note").textContent = "That recording couldn't be read. Try once more, or use a sound file."; } };
  mr.start(250); tick();
}
const stopRecording = () => recording?.stop();
$("rec").onclick = () => recording ? stopRecording() : record();
$("file").onchange = async e => { const f = e.target.files[0]; e.target.value = ""; if (!f) return; halt(); $("voice-note").textContent = "Reading the sound file"; const id = chosen; try { await takeIn(id, f); if (voices.get(id).buffer.duration > 90) toast("That is a long recording for one scene. Shorter scenes look better."); changed("start"); } catch { form(); $("voice-note").textContent = "This browser can't read that file. Try an MP3, M4A or WAV."; } };
$("hear").onclick = () => { const x = shotOf(chosen); play(x.at, x.at + x.dur); };
$("mute").onclick = () => { const id = chosen, v = voices.get(id); voices.delete(id); ask("voice", "readwrite", s => s.delete(id)); changed(); toast("Voice removed", "Undo", () => { voices.set(id, v); ask("voice", "readwrite", s => s.put(v.blob, id)); changed(); }); };

// ---------------------------------------------------------------- saving the video
let quit = false, url = null;
$("make").onclick = async () => {
  halt(); if (recording) return stopRecording(); const d = $("maker"); $("busy").hidden = false; $("done").hidden = $("failed").hidden = true; $("bar").value = 0; $("maker-title").textContent = "Making your video"; $("maker-note").textContent = "Keep this page open."; quit = false; d.showModal(); let lock; navigator.wakeLock?.request("screen").then(l => lock = l).catch(() => {}); const t0 = performance.now();
  try {
    const r = await render(film, voices, film.look, p => { $("bar").value = p; const s = (performance.now() - t0) / 1000; if (p > .08 && p < 1) $("maker-note").textContent = `Keep this page open. About ${Math.max(1, Math.round(s / p - s))} seconds left.`; }, () => quit); if (!r) return d.close();
    if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(r.blob); window.lastVideo = r; $("result").src = url; $("save").href = url; $("busy").hidden = true; $("done").hidden = false; $("maker-title").textContent = "Your video is ready"; const mb = r.blob.size / 1048576;
    $("done-note").textContent = `${r.dur.toFixed(0)} seconds, ${mb.toFixed(1)} MB, 1080 by 1920.${r.codec === "avc" ? "" : " This browser made it in a newer format that some phones and apps can't open. For the usual kind, use Chrome, Edge or Safari."}`;
    const file = new File([r.blob], "my-inked-film.mp4", { type: "video/mp4" }); $("share").hidden = !navigator.canShare?.({ files: [file] }); $("share").onclick = () => navigator.share({ files: [file] }).catch(() => {});
  } catch (e) { console.error(e); $("busy").hidden = true; $("failed").hidden = false; $("maker-title").textContent = "The video wasn't made"; $("fail-note").textContent = e.message === "no-encoder" ? "This browser can't make videos. Open this page in a newer Chrome, Edge or Safari." : "Something stopped it. Close other tabs, then try again. Your film is still here."; }
  finally { lock?.release?.().catch(() => {}); }
};
$("stop").onclick = () => quit = true; $("close").onclick = $("close2").onclick = () => $("maker").close(); $("maker").addEventListener("cancel", e => { if (!$("busy").hidden) { e.preventDefault(); quit = true; } }); $("maker").addEventListener("close", () => { $("result").pause(); show(); });
$("new").onclick = () => { const old = film, oldVoices = new Map(voices); film = { look: { ...film.look }, scenes: [scene()] }; voices.clear(); chosen = film.scenes[0].id; T = 0; $("strip").replaceChildren(); changed(); toast("Started a new film", "Undo", () => { film = old; voices = oldVoices; chosen = film.scenes[0].id; $("strip").replaceChildren(); changed(); }); };

// ---------------------------------------------------------------- start
addEventListener("visibilitychange", () => { if (document.hidden) { halt(); } });
(async () => {
  document.fonts?.load("700 84px Fredoka").then(() => tl && show()).catch(() => {}); const kept = await ask("film", "readonly", s => s.get("now"));
  if (kept?.scenes?.length) { film = { look: kept.look || {}, scenes: kept.scenes.filter(s => ACTIONS[s.action] && PLACES[s.place] && FRAMINGS[s.framing]).map(s => ({ ...scene(), ...s })) }; if (!film.scenes.length) film = sample(); chosen = film.scenes[0].id; const keys = await ask("voice", "readonly", s => s.getAllKeys()) || []; for (const id of keys) { if (film.scenes.some(s => s.id === id)) { const b = await ask("voice", "readonly", s => s.get(id)); if (b) await takeIn(id, b, false).catch(() => {}); } else ask("voice", "readwrite", s => s.delete(id)); } }
  tl = timeline(film, voices); form(); cards(); await refresh(Math.min(.9, tl.shots[0].dur / 2)); if (!supported()) toast("This browser can show your film but can't save it as a video. Use a newer Chrome, Edge or Safari.");
})();

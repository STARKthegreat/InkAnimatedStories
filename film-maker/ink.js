// Plays the clips that make/build.py draws: flat shapes and pen lines, put on a canvas.
export const W = 1080, H = 1920;

async function bytes(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`Could not load ${url} (${r.status})`);
  let b = new Uint8Array(await r.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  return b;
}

/** One action in one framing. thin: narrower pen lines, for pictures that will be enlarged. frames[f][m] lists the shapes for frame f with mouth m, back to front. */
export async function loadClip(url, thin = 1) {
  const b = await bytes(url), n = new DataView(b.buffer, b.byteOffset).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n)));
  let i = 4 + n;
  const num = () => { let v = 0, s = 1, c; do { c = b[i++]; v += (c & 127) * s; s *= 128; } while (c & 128); return v % 2 ? -(v + 1) / 2 : v / 2; };
  const q = head.q, shapes = [], whites = new Map();
  for (let k = num(); k > 0; k--) {
    const kind = b[i++], col = head.cols[b[i++]], p = new Path2D(), box = col === "eye" ? [1e9, 1e9, -1e9, -1e9] : null; let kept = 0;
    for (let c = num(); c > 0; c--) {
      const m = num(), xs = new Float32Array(m), ys = new Float32Array(m), hw = kind === 1 ? new Float32Array(m) : null; let x = 0, y = 0, h = 0;
      for (let j = 0; j < m; j++) { x += num(); y += num(); xs[j] = x / q; ys[j] = y / q; if (box) { box[0] = Math.min(box[0], x / q); box[1] = Math.min(box[1], y / q); box[2] = Math.max(box[2], x / q); box[3] = Math.max(box[3], y / q); } if (hw) { h += num(); hw[j] = (h / 16 + .34) * thin; } }
      if (hw) pen(p, xs, ys, hw); else soft(p, xs, ys);
      kept++;
    }
    if (box && kept) whites.set(shapes.length, box);
    shapes.push(kept ? { kind, col, p } : null);
  }
  const lists = [];
  for (let k = num(); k > 0; k--) { const m = num(), l = new Int32Array(m); let at = -1; for (let j = 0; j < m; j++) l[j] = at = at + num() + 1; lists.push(l); }
  const seen = lists.filter((_, j) => j % head.mouths === 0).map(l => { let x = 0, y = 0, k = 0; for (const j of l) { const o = whites.get(j); if (o) { x += (o[0] + o[2]) / 2; y += (o[1] + o[3]) / 2; k++; } } return k ? [x / k, y / k] : null; });
  const some = seen.filter(Boolean), mean = i => some.length ? some.reduce((v, e) => v + e[i], 0) / some.length : [W / 2, 800][i], eyes = [mean(0), mean(1)], N = seen.length;
  // where the camera looks in a face shot: it follows her eyes, softly
  const look = seen.map((_, f) => { let x = 0, y = 0, k = 0; for (let d = -8; d <= 8; d++) { let g = f + d; if (g >= N) g -= head.loop; if (g < 0) g = head.start ? 0 : g + N; const e = seen[g] || eyes, w = 9 - Math.abs(d); x += e[0] * w; y += e[1] * w; k += w; } return [eyes[0] + .75 * (x / k - eyes[0]), eyes[1] + .6 * (y / k - eyes[1])]; });
  return { ...head, shapes, lists, look };
}
/** A flat shape: corners stay, long runs are lightly rounded. */
function soft(p, x, y) { p.moveTo(x[0], y[0]); for (let j = 1; j < x.length; j++) p.lineTo(x[j], y[j]); p.closePath(); }
/** A pen line: centre line and half width, turned into an outline. */
function pen(p, x, y, h) {
  const n = x.length, nx = new Float32Array(n), ny = new Float32Array(n);
  for (let j = 0; j < n; j++) { const a = Math.max(0, j - 1), b = Math.min(n - 1, j + 1); let dx = x[b] - x[a], dy = y[b] - y[a]; const l = Math.hypot(dx, dy) || 1; nx[j] = -dy / l; ny[j] = dx / l; }
  const side = (s, j) => [x[j] + nx[j] * h[j] * s, y[j] + ny[j] * h[j] * s];
  p.moveTo(...side(1, 0));
  curve(p, j => side(1, j), 0, n - 1); p.lineTo(...side(-1, n - 1)); curve(p, j => side(-1, n - 1 - j), 0, n - 1); p.closePath();
}
const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
function curve(p, at, a, b) {
  if (b - a < 2) { p.lineTo(...at(b)); return; }
  for (let j = a + 1; j < b; j++) { const c = at(j), d = at(j + 1); p.quadraticCurveTo(c[0], c[1], ...(j + 1 === b ? d : mid(c, d))); }
}

/** Frame of a clip for a time in seconds: the start once, then the loop for as long as needed. */
export function frameAt(clip, t) { const f = Math.floor(t * clip.fps + 1e-6); return f < clip.start + clip.loop ? f : clip.start + (f - clip.start) % clip.loop; }

/** Draws her. colours: palette name -> css colour. The ground shadow is drawn by the caller, see shadowOf. */
export function drawFigure(ctx, clip, f, mouth, colours, shade) {
  if (clip.mouths < 2) mouth = 0;
  const l = clip.lists[f * clip.mouths + (mouth ? Math.max(1, Math.round(mouth * (clip.mouths - 1) / 3)) : 0)];
  ctx.lineJoin = "round"; ctx.lineWidth = 1.1;
  for (const i of l) {
    const s = clip.shapes[i]; if (!s || s.kind === 3) continue;
    if (s.kind === 2) { ctx.fillStyle = shade; ctx.fill(s.p, "evenodd"); continue; }
    const c = colours[s.col] || s.col; ctx.fillStyle = c;
    if (s.kind === 0) { ctx.fill(s.p, "evenodd"); ctx.strokeStyle = c; ctx.stroke(s.p); } else ctx.fill(s.p, "nonzero");
  }
}
export function shadowOf(clip, f) { for (const i of clip.lists[f * clip.mouths]) { const s = clip.shapes[i]; if (s && s.kind === 3) return s.p; } return null; }

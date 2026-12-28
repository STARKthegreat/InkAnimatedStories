"""Faces. The head itself acts: lips part, corners pull, the jaw drops, using MakeHuman's own expression shapes.
Lips and the inside of the mouth are painted on the head, teeth and tongue are real pieces inside it, and eyes are
painted on the skin, so a face holds together from the front, three-quarter and side.
This is the one place to change how faces look. The rest of the kit uses only expr, face_shape, mouth_meshes, face_map, paint_face, face_lines, brow, lips and ring."""
import math, functools
from types import SimpleNamespace
import numpy as np, cv2
from . import mh
from .mh import Y, nrm
from .ink3d import *
from .people import *

EX0 = dict(lid=.25, low=0., look=(0, 0), tilt=.0, brow=0., knit=0., sad=0., arch=0., open=0., teeth=0., smile=0., wide=1., round=0., squint=(0, 0), pop=(0, 0), pupil=1., jawx=0., stretch=0., sneer=0., puff=0., smirk=0., sweat=0., tear=0., trail=0., crease=0., lower=1.)
def two(v): return tuple(v) if hasattr(v, "__len__") else (v, v)
def soft(x, lim): return lim * math.tanh(x / lim)
def expr(ex):
    """Expression settings with their limits: strong, but never past what a face can do."""
    e = dict(EX0); e.update(ex or {}); e["pop"] = tuple(soft(max(0, p), 1.) for p in two(e["pop"])); e["squint"] = two(e["squint"]); e["arch"] = two(e["arch"]); e["pupil"] = two(e["pupil"])
    if e["knit"] < 0: e["sad"] = max(e["sad"], min(1., -e["knit"]))                                     # brows up in the middle
    e["wide"] = float(np.clip(e["wide"], .8, 1.22)); e["open"] = soft(max(0, e["open"]), 1.15); e["stretch"] = soft(e["stretch"], .07); e["smile"] = soft(e["smile"], 1.1); e["knit"] = float(np.clip(e["knit"], 0, 1)); e["brow"] = soft(e["brow"], .16); e["jawx"] = soft(e["jawx"], .10); return e

# ---------------------------------------------------------------- the lips: rings of points round the mouth, outside to inside
SEEDS = (5342, 362, 455, 466, 467, 509, 468, 474, 520)
@functools.lru_cache(None)
def lips():
    """Rings (left half from the top, down to the bottom; right half) and a depth value per point: 0 skin, 1 lip edge ... 6 where lips meet, 10 inside."""
    V, _, G = mh.raw(); Q = np.array([[t[0] for t in q] for q in G["body"]]); nb, qs = {}, {}
    for i, q in enumerate(Q):
        for k in range(4): a, b = q[k], q[(k + 1) % 4]; nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a); qs.setdefault(q[k], set()).add(i)
    mid = {v for v in nb if abs(V[v, 0]) < 2e-3}
    def half(v, sg):
        p = [v, next(w for w in nb[v] if sg * V[w, 0] > 2e-3 and len(run(v, w)) == 20)]; return run(*p)
    def run(v, w):
        p = [v, w]
        while p[-1] not in mid and len(p) < 40:
            n = [u for u in nb[p[-1]] if u != p[-2] and not (qs[u] & qs[p[-1]] & qs[p[-2]])]
            if len(n) != 1: return p + [-1]
            p.append(n[0])
        return p
    R = [(half(s, 1), half(s, -1)) for s in SEEDS]; dep = np.zeros(len(V)); up = np.zeros(len(V))
    for i, (a, b) in enumerate(R):
        for h in (a, b):
            for j, v in enumerate(h): dep[v] = i; up[v] = 1 - 2 * sstep(np.array(float(j)), 8, 12)
    wall = {v for h in R[-1] for v in h}; todo = [w for v in wall for w in nb[v] if dep[w] == 0 and V[w, 2] < V[v, 2]]; seen = set(wall)
    inner = next(w for w in nb[R[-1][0][0]] if w in mid and dep[w] == 0); todo = [inner]
    while todo:
        v = todo.pop()
        if v in seen: continue
        seen.add(v); dep[v] = 10; todo += [w for w in nb[v] if w not in seen]
    return R, dep, up
def ring(i, part):
    """Point numbers along ring i: 'up' and 'low' run from his right to his left, 'all' goes right round."""
    (a, b) = lips()[0][i]; u = b[9::-1] + a[1:10]; l = b[10:] + a[-2:9:-1]
    return {"up": u, "low": l, "all": b[9::-1] + a[1:] + b[-2:9:-1]}[part]

# ---------------------------------------------------------------- the shape of the head for an expression
@functools.lru_cache(None)
def unit(kind, name):
    """One MakeHuman expression shape, scaled to this character's head."""
    b = body(kind); w = head_weight(kind)[:, None]; return mh.target("expression/" + name) * (1 + w * (np.array(PEOPLE[kind]["prop"]["head"]) * PEOPLE[kind]["size"] - 1))
@functools.lru_cache(None)
def head_weight(kind):
    b = body(kind); return np.clip(b.W[:, [i for i, k in enumerate(b.order) if k.startswith(HEADBONES)]].sum(1), 0, 1)
def face_shape(D, ex):
    b = D["b"]; k = b.kind; e = expr(ex); F = PEOPLE[k]["face"]; hc = D["hc"]; hs = PEOPLE[k]["size"]; V = b.V0; q = (V - hc) / hs; x, y, z = q.T; w = head_weight(k); d = np.zeros_like(V); U = lambda n: unit(k, n)
    L = sstep(x, -.10, .10)[:, None]; o, sm, te = e["open"], e["smile"], e["teeth"]
    d += U("mouth-open") * 1.25 * o
    for S, m in ((L, 1), (1 - L, -1)):
        s = sm + e["smirk"] * m
        d += S * (U("mouth-corner-puller") * 1.6 * max(0, s) + U("mouth-depression") * .8 * max(0, -s))
        if e["sneer"] * m > 0: d += S * (U("nose-left-elevation") + U("nose-right-elevation")) * .8 * abs(e["sneer"])
    if te > 0: gr = te * (1 - sstep(np.array(sm), .1, .6)); d += U("mouth-upward-retraction") * (.35 * te + .25 * gr) + U("mouth-depression-retraction") * (.30 * te + .55 * gr) * (1 - .5 * min(1, o)) + U("mouth-depression") * .30 * gr      # a grin lifts, a snarl squares off
    if e["round"] > 0: d += U("mouth-pursing") * .55 * e["round"] + U("mouth-protusion") * .3 * e["round"]
    my = D["mouth"]; near = np.exp(-((y - my) / .42) ** 2) * sstep(z, .3, .8)
    d[:, 0] += hs * near * x * (e["wide"] - 1) * .55; d[:, 0] += hs * e["jawx"] * sstep(my + .1 - y, 0, .4) * sstep(z, .1, .6)
    if e["puff"]:
        for sd in (-1, 1): c = np.exp(-(((x - sd * .52) / .24) ** 2 + ((y - my - .12) / .22) ** 2)) * (z > .1); d[:, 0] += hs * c * sd * .10 * e["puff"]; d[:, 2] += hs * c * .10 * e["puff"]
    lift = e["brow"]; br = np.exp(-(((y - F["y"] - .24) / .16) ** 2)) * sstep(z, .3, .8); d[:, 2] += hs * br * (.05 * e["knit"]); d[:, 1] += hs * br * lift * .5
    V = V + d * w[:, None]
    if e["stretch"]: st = e["stretch"]; q = V - hc; y0 = (my - .4) * hs; V = V.copy(); V[:, 1] += w * np.clip(q[:, 1] - y0, 0, 9) * st; V[:, 0] -= w * q[:, 0] * st * .5
    return V

def mouth_meshes(D, p, ex):
    """Teeth and tongue: small pieces that sit inside the head and follow the skull and the jaw."""
    e = expr(ex); k = D["b"].kind; hc = D["hc"]; hs = PEOPLE[k]["size"]; V0 = D["b"].V0; te_ = e["teeth"]
    if e["open"] < .04 and e["teeth"] < .08: return []
    c = V0[ring(6, "up")]; m = c[len(c) // 2]; jaw = unit(k, "mouth-open")[591] * 1.25 * e["open"]; wd = (1 + (e["wide"] - 1) * .4) * (1 - .30 * e["round"]); X_ = np.linspace(-1, 1, 21); half = (c[-1, 0] - c[0, 0]) / 2 * 1.06 * wd; zb = m[2] - .075 * hs; zf = lambda u: zb - .17 * hs * u ** 2; show = .035 * hs * min(1, te_ + max(0, e["smile"]))
    at = lambda P: p.P["head"] + (np.asarray(P) - hc) @ p.Rg["head"].T
    def band(y0, y1, off, sc=1.): A = np.array([[m[0] + u * half * sc, y + (.03 * hs * u * u if y1 > y0 else 0), zf(u) - dz] for y, dz in ((y0, .02), (y1, 0.)) for u in X_]) + off; n = len(X_); T = [t for i in range(n - 1) for t in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))]; return at(A), np.array(T)
    o = []; T1 = band(m[1] + .16 * hs, m[1] - .045 * hs - show, 0); o.append(Mesh(T1[0], T1[1], np.full(len(T1[1]), ID["tooth"]), "teeth", lw=.4))
    T2 = band(m[1] - .20 * hs, m[1] - .055 * hs - show * .6, jaw + [0, 0, -.045 * hs], .95); o.append(Mesh(T2[0], T2[1], np.full(len(T2[1]), ID["tooth"]), "teeth", lw=.4))
    if not e["lower"]: o.pop()                              # seen from above with the mouth barely open: only the upper row reads
    elif e["open"] > .2:
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 17), np.linspace(0, np.pi / 2, 6)); P = np.stack([m[0] + .62 * half * np.cos(u) * np.cos(v), m[1] - .25 * hs + .14 * hs * np.sin(v), zb - .30 * hs + .24 * hs * np.sin(u) * np.cos(v)], -1).reshape(-1, 3) + jaw; T = [t for j in range(5) for i in range(16) for t in ((j * 17 + i, j * 17 + i + 1, j * 17 + 17 + i), (j * 17 + i + 1, j * 17 + 18 + i, j * 17 + 17 + i))]
        T = np.array(T); o.append(Mesh(at(P), np.concatenate([T, T[:, ::-1]]), np.full(2 * len(T), ID["tongue"]), "teeth", lw=.4))
    for q in o: q.strict = 1
    return o

# ---------------------------------------------------------------- eyes, brows and paint as a flat map laid on the front of the head
TX, TS = 1.15, 900                                               # map covers +-TX across, TS dots to the unit
def eye(F, e, i):
    """Outline of eye i (0 his right): upper and lower lid heights over u = -.5 (nose side) .. .5, in face units."""
    pp = e["pop"][i]; lid = e["lid"] + e["squint"][i]; op = float(np.clip(1.22 - 1.05 * lid, 0, 1.25)) * (1 + .38 * pp); u = np.linspace(-.5, .5, 33); el = np.sqrt(np.maximum(0, 1 - (2 * u) ** 2)); a = F.get("peak", 0.)
    v = 2 * (u - a * .16 * (1 - (2 * u) ** 2)); top = F["h"] * op * np.maximum(0, 1 - np.abs(v) ** 2.1) ** .85; g = sstep(top / F["h"], .10, .55)
    top = top - g * F["h"] * (e["knit"] * .62 - e["sad"] * .30) * (.5 - u) + g * F["h"] * .18 * e["sad"] * (u - .5)
    bot = -F["h"] * .62 * (1 - .55 * e["low"]) * min(1., .55 + .45 * op) * (1 + .22 * pp) * np.maximum(0, 1 - np.abs(2 * (u + .06 * (1 - (2 * u) ** 2))) ** 2.4) ** .8
    if op < .12: m = -F["h"] * .30 * el; top, bot = m + .004, m - .004
    w = F["w"] * (1 + .03 * pp); y0 = F["y"] + (e["tilt"] * .15 + F.get("cant", .05)) * w * u; return u, w, np.maximum(top, bot + .003) + y0, bot + y0, op
def face_map(kind, ex, brows=True):
    e = expr(ex); F = PEOPLE[kind]["face"]; n = int(2 * TX * TS); M = np.full((n, n), -1, np.int16); q = lambda P: np.round((np.stack([np.asarray(P)[:, 0] + TX, TX - np.asarray(P)[:, 1]], 1) * TS) * 16).astype(np.int32)
    put = lambda P, c, m=None: cv2.fillPoly(M, [q(P)], int(ID[c]), cv2.LINE_8, 4)
    style = PEOPLE[kind]["style"]; old, fem = style == "old", style == "woman"
    for s in (-1, 1):
        i = 0 if s < 0 else 1; u, w, T, B, op = eye(F, e, i); X_ = (F["x"] + u * w) * s
        if op >= .12:
            E = np.r_[np.c_[X_, T], np.c_[X_, B][::-1]]; put(E, "eye"); mk = np.zeros((n, n), np.uint8); cv2.fillPoly(mk, [q(E)], 1, cv2.LINE_8, 4); keep = M.copy()
            hh = T.max() - F["y"]; ir = F["iris"] * (1 - .10 * e["pop"][i]) * e["pupil"][i]; ix, iy = F["x"] * s + e["look"][0] * w * .27, F["y"] + .012 + e["look"][1] * F["h"] * .48; th = np.linspace(0, 2 * np.pi, 40, endpoint=False); C_ = lambda r, dx=0, dy=0: np.c_[ix + dx + r * np.cos(th), iy + dy + r * np.sin(th)]
            sh = .20 * F["h"] * min(1, op); put(np.r_[np.c_[X_, T + .05], np.c_[X_, T - sh][::-1]], "eye_d"); put(C_(ir), "iris"); put(C_(ir * .52), "ink"); put(C_(ir * .20, -.32 * ir, .34 * ir), "white"); M[mk == 0] = keep[mk == 0]
        by, C1, th_ = brow(F, e, i); jag = .008 * np.sin(np.arange(len(C1)) * 2.1) * (not fem)
        if brows: f = np.linspace(0, 1, len(C1)); tk = F["bt"] * np.clip(f / .10 + .45, 0, 1) * (1 - .80 * np.clip((f - .35) / .65, 0, 1) ** 1.5); put(np.r_[np.c_[C1[:, 0] * s, C1[:, 1] + tk * .55 + jag], np.c_[C1[:, 0] * s, C1[:, 1] - tk * .45][::-1]], "hair")
    for s in (-1, 1): nx, ny = F["nw"] * .50 * s, F["ny"]; th = np.linspace(0, 2 * np.pi, 24); put(np.c_[nx + .30 * F["nw"] * np.cos(th), ny + .022 * np.sin(th) + .10 * (np.cos(th) * s) * .30 * F["nw"]], "ink")
    for pts, c in F.get("paint", ()):
        for s in (-1, 1): put([(x * s, y) for x, y in pts], c)
    return M
def brow(F, e, i):
    pp = e["pop"][i]; by = F["y"] + F["h"] * (1 + .30 * pp) + F["bg"] + e["brow"] + .05 * pp - .045 * max(0, e["knit"] - .6) / .4; k, sd, ar = e["knit"], e["sad"], e["arch"][i]; x = F["x"]; w = F["w"]
    c = [(x - .56 * w + .03 * (1 - k), by - .115 * k + .075 * sd), (x - .22 * w, by + .015 - .045 * k + .03 * sd + .03 * ar), (x + .20 * w, by + .055 + .10 * ar - .015 * sd), (x + .60 * w, by + .0 + .045 * ar - .06 * sd + .02 * k)]
    c = catmull(c, 7); top = F.get("top"); c[:, 1] = c[:, 1] - max(0, c[:, 1].max() + F["bt"] * .5 - top) if top else c[:, 1]; return by, c, F["bt"]

def paint_face(D, A, id, ex, M):
    """Lips, mouth and the face map, laid over a head's base colours."""
    R = A[:, :3]; q = R - D["hc"]; dep, up = A[:, 11], A[:, 12]; hd = A[:, 3] > .5; fem = PEOPLE[D["b"].kind]["style"] == "woman"
    m = np.where(hd & (q[:, 2] > .12) & (np.abs(q[:, 0]) < TX - .01) & (np.abs(q[:, 1]) < TX - .01) & (dep < .5))[0]
    if len(m): c = M[np.clip(((TX - q[m, 1]) * TS).astype(int), 0, M.shape[0] - 1), np.clip(((q[m, 0] + TX) * TS).astype(int), 0, M.shape[1] - 1)]; g = c >= 0; id[m[g]] = c[g]
    lp = hd & (dep > (2.8 if fem else 1.9)); id[lp & (up > 0)] = ID["lipf_d" if fem else "lip_d"]; id[lp & (up <= 0)] = ID["lipf" if fem else "lip"]; e = expr(ex); shut = e["open"] < .05 and e["teeth"] < .08; id[hd & (dep > 6.6)] = ID[("lipf_d" if fem else "lip_d") if shut else "mouth"]; return id

# ---------------------------------------------------------------- pen lines
def face_lines(actor, cam, cv, W0, ppu, ex, drawn, bm):
    D = actor.D; an, hc, kind = D["an"], D["hc"], actor.kind; e = expr(ex); F = PEOPLE[kind]["face"]; hb = hc[:2]; who = PEOPLE[kind]; old, fem = who["style"] == "old", who["style"] == "woman"; hs = D["hs"]
    def line(pts, w, t=12, col=INKC, n=7, **kw): P = catmull(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); drawn(an.cast(P * hs + hb, "z", 1, D["headtri"]), W0 * w, col, t, eps=.12, head=True, **kw)
    def pin(i, part, w, lo=0, hi=None, **kw): v = ring(i, part)[lo:hi]; drawn(D["vert"](v), W0 * w, INKC, kw.pop("t", 10), eps=.09, head=None, sm=1, **kw)
    def fill(pts, col):
        """A filled shape on the skin."""
        P = catmull(pts, 6, closed=True); a = an.cast(P * hs + hb, "z", 1, D["headtri"]); p3 = an.at(actor.V, a); n = vnormals(actor.V, D["T"]); q = cam.proj(p3)
        if np.mean(np.einsum("ij,ij->i", an.at(n, a), nrm(cam.pos - p3))) > .08: cv.poly(q, C[col], mask=bm, z=q[:, 2].mean(), bias=.2)
    o, sm, te, k = e["open"], e["smile"], e["teeth"], e["knit"]; ex_, ey, w = F["x"], F["y"], F["w"]; my = D["mouth"]; mw = D["mouthw"]
    for s in (-1, 1):
        i = 0 if s < 0 else 1; u, ww, T, B, op = eye(F, e, i); X_ = (F["x"] + u * ww) * s; shut = op < .12
        if shut: line(np.c_[X_, B][::4], 1.5, t=8); line([(X_[-1], B[-1]), (X_[-1] + .05 * s, B[-1] - .012)], .8, t=5)
        else:
            tail = [(X_[-1] + (.05 if fem else .025) * s, T[-1] + (.045 if fem else -.012))]; line(np.r_[np.c_[X_, T][::4], tail], 2.0 if fem else 1.6, t=9); line(np.c_[X_, B][9:31:4], .55, t=9)
        if fem and not shut: line([(X_[-3], T[-3]), (X_[-3] + .06 * s, T[-3] + .055)], .8, t=5)
        cr = T.max() - F["y"]; line([((ex_ - .36 * w) * s, ey + cr * .62 + .045), (ex_ * s, ey + cr + .052), ((ex_ + .42 * w) * s, ey + cr * .58 + .045)], .45)
        if not fem and (old or e["low"] > .2 or e["crease"] > .3): line([((ex_ - .34 * w) * s, B.min() - .055), (ex_ * s, B.min() - .085), ((ex_ + .36 * w) * s, B.min() - .045)], .55)
        if old:                                               # age: crow's feet, a second fold under the eye, a hollow cheek; a few lines, each with a job
            for a, l in ((.09, .30), (.0, .36), (-.10, .32)): line([((ex_ + .64 * w) * s, ey + a * .5), ((ex_ + (.64 + l * .6) * w) * s, ey + a * 1.2), ((ex_ + (.64 + l) * w) * s, ey + a * 2.1 - .02)], .55, t=7)
            line([((ex_ - .20 * w) * s, B.min() - .135), ((ex_ + .10 * w) * s, B.min() - .155), ((ex_ + .44 * w) * s, B.min() - .105)], .5, t=8)
            line([((ex_ - .46 * w) * s, ey - .10), ((ex_ - .30 * w) * s, ey - .20), ((ex_ - .02 * w) * s, ey - .255)], .5, t=8)
            line([((ex_ + .42 * w) * s, ey - .26), ((ex_ + .30 * w) * s, ey - .44), ((ex_ + .36 * w) * s, ey - .62)], .6, t=9); line([((ex_ + .62 * w) * s, ey - .34), ((ex_ + .52 * w) * s, ey - .50), ((ex_ + .56 * w) * s, ey - .64)], .45, t=9)
        elif sm > .55 and not fem: line([((ex_ + .64 * w) * s, ey - .01), ((ex_ + .84 * w) * s, ey - .035)], .45, t=6)
        if k > .35: line([(.055 * s, ey + .20 + e["brow"]), (.070 * s, ey + .11)], .5 + .6 * k, t=6)
        nw, ny = F["nw"], F["ny"]; fl = .02 * max(0, e["sneer"] * s) + .015 * min(1, k + o)
        line([((nw * .92 + fl) * s, ny - .005), ((nw * 1.06 + fl) * s, ny + .055 + fl), ((nw * .90 + fl) * s, ny + .125 + fl)], .8 if not fem else .6)
        fold = max(0, sm - .35) * 1.2 + max(0, o - .25) * (.25 if fem else .8) + abs(e["sneer"]) * .8 + (.75 if old else 0) + e["crease"]
        if fold > .15: a = min(1, fold); line([((nw * 1.12 + .02) * s, ny + .10), ((mw * .98 + .06 * max(sm, 0) + .05) * s, (ny + my) / 2 + .04), ((mw * 1.12 + .07 * max(sm, 0) + .02) * s, my + .06 - .10 * a * (old or o > .5))], (.45 if fem else .55) + .3 * a * (not fem))
        if old: line([((mw + .10) * s, my + .02), ((mw + .14) * s, my - .10), ((mw + .08) * s, my - .22)], .55, t=8)
    line([(-F["nw"] * .28, F["ny"] - .022), (0, F["ny"] - .045), (F["nw"] * .28, F["ny"] - .022)], .55 if fem else .7)
    side = F.get("nside", 1); line([(.085 * side, ey - .02), (.080 * side, ey - .16)], .4)
    up = max(0, e["brow"] * 6) + max(e["pop"]) * .8; nf = who["wrinkles"] if who["wrinkles"] is not None else 3 if old else 0; nf += int(up > .45) + int(up > .95 and not fem); fy = brow(F, e, 1)[1][:, 1].max() + (.13 if not old else .10)
    if not who["paint"] and who["hair"] is not None: nf = min(nf, max(0, int((who["hair"] - .06 - fy) / .075) + 1))      # not over the hair
    for j in range(nf if not F.get("top") else 0): line([((-.30 + .03 * j), fy + .075 * j), (-.12, fy + .02 + .075 * j), (.10, fy + .012 + .075 * j), ((.30 - .03 * j), fy + .075 * j)], .5 - .05 * j)
    if who["art"]: who["art"](SimpleNamespace(line=line, fill=fill, e=e, F=F, brow=[brow(F, e, i) for i in (0, 1)], mouth=my, mouthw=mw, lip=D["lipw"]))      # a scar, a moustache
    # mouth: where the lips meet, their edge, the dent under the lower lip
    lw = D["lipw"]
    if o < .05 and te < .08: pin(6, "up", 1.35, t=9)
    else: pin(6, "up", 1.05, t=9); pin(6, "low", .95, t=9)
    r_ = 3 if fem else 2; pin(r_, "low", .55, 4, -4); pin(r_, "up", .38 if fem else .30, 2, -2)
    if sm > .3 or abs(e["smirk"]) > .25:                      # a tuck at the corner of a smile
        for s in (-1, 1):
            if sm + e["smirk"] * s > .35: line([((mw + .035) * s, my + .055), ((mw + .062) * s, my + .005), ((mw + .045) * s, my - .045)], .6, t=6)
    line([(-.13, my - lw - .07 - .28 * o), (0, my - lw - .09 - .30 * o), (.13, my - lw - .07 - .28 * o)], .5)
    if old: line([(-.17, my - lw - .19 - .28 * o), (0, my - lw - .22 - .30 * o), (.17, my - lw - .19 - .28 * o)], .4)
    def spot(c, r):
        """A bead of sweat: placed on the skin, drawn upright in the picture, so it is a drop from every side."""
        a = an.cast(np.array([c]) * hs + hb, "z", 1, D["headtri"]); p3 = an.at(actor.V, a); n = vnormals(actor.V, D["T"]); q = cam.proj(p3)[0]
        if r < .008 or np.einsum("ij,ij->i", an.at(n, a), nrm(cam.pos - p3))[0] < .12: return
        P = catmull(np.array([(0, -2.3), (.62, -.5), (.80, .45), (0, 1.15), (-.80, .45), (-.62, -.5)]) * r * hs * ppu, 5, closed=True) + q[:2]; cv.poly(P, C["drop"], mask=bm, z=q[2], bias=.2); cv.line(np.r_[P, P[:1]], W0 * .5, z=q[2], bias=.2, sm=0, t0=0, t1=0, mask=bm)
    if e["sweat"] > 0 or e["tear"] > 0: drops(e, F, fill, line, spot)

def drops(e, F, fill, line, spot):
    """Sweat and tears."""
    if e["sweat"] > 0:
        for j, (sx, sy, sz) in enumerate([(-.58, .62, 1.), (.60, .50, .9), (-.60, .22, .8), (.34, .86, .8)][:int(round(4 * min(1, e["sweat"])))]):
            sl = (e.get("st", 0) * .16 + j * .31) % 1.; spot((sx, sy + .05 - .22 * sl), .046 * sz * min(1, 6 * sl, 6 * (1 - sl)))
    if e["tear"] > 0 and e["trail"]:                             # a wet track with a drop that rolls down it
        for s in (-1, 1):
            y1 = F["y"] - F["h"] * .60; n = .66 * min(1, e["tear"]); u = np.linspace(0, 1, 9); x = lambda q: (F["x"] + .035 + .045 * np.sin(q * 2.6)) * s; T = np.c_[x(u), y1 - n * u]; w = .010 + .005 * u; fill(np.r_[T + np.c_[w, 0 * w], (T - np.c_[w, 0 * w])[::-1]], "drop")
            r = .034; q = .25 + .75 * ((e.get("st", 0) * .55 + .37 * (s > 0)) % 1.) if e["tear"] >= .9 else 1.; th = np.linspace(0, 2 * np.pi, 13)[:-1]; D = np.c_[np.sin(th) * r * (1 - .55 * (np.cos(th) > .6)), np.cos(th) * r * (1 + .7 * (np.cos(th) > .6))] + [x(q), y1 - n * q]; fill(D, "drop"); line(np.r_[D, D[:1]], .35, t=2)
    elif e["tear"] > 0:
        for s in (-1, 1): y1 = F["y"] - F["h"] * .62; y2 = y1 - .70 * e["tear"]; x = (F["x"] + .02) * s; P = [(x - .018, y1), (x + .018, y1), (x + .02 + .01 * s, (y1 + y2) / 2), (x + .038 + .03 * s, y2 + .02), (x + .03 * s, y2 - .035), (x - .032 + .03 * s, y2 + .02), (x - .014 + .01 * s, (y1 + y2) / 2)]; fill(P, "drop"); line(P + [P[0]], .4, t=2)

"""Faces: how the head changes shape with an expression, and everything drawn on it.
This is the one place to change how faces look. The rest of the kit uses only EX0, GEOM, two, face_shape(D, ex) and face(...)."""
import math
from types import SimpleNamespace
import numpy as np
from .mh import nrm
from .ink3d import *
from .people import *

GEOM = ("open", "jawx", "smile", "stretch", "pop", "sneer", "puff", "smirk")
EX0 = dict(lid=.25, low=0., look=(0, 0), tilt=.0, brow=0., knit=0., arch=0., open=0., teeth=0., smile=0., wide=1., squint=(0, 0), pop=(0, 0), pupil=1., jawx=0., stretch=0., sneer=0., puff=0., smirk=0., sweat=0., tear=0.)
def two(v): return v if hasattr(v, "__len__") else (v, v)
def face_shape(D, ex):
    """The head itself changes shape: the jaw drops, corners pull, the skull stretches and squashes."""
    b = D["b"]; V = b.V0.copy(); e = dict(EX0); e.update(ex); F = PEOPLE[b.kind]["face"]; hc = D["hc"]
    if "hw" not in D: D["hw"] = np.clip(b.W[:, [i for i, k in enumerate(b.order) if k.startswith(("head", "jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye"))]].sum(1), 0, 1)
    w = D["hw"]; q = V - hc; x, y, z = q.T; my, s = F["my"], F["mw"] / .25; fr = sstep(z, -.25, .55); d = np.zeros_like(q)
    jaw = sstep(my + .02 - y, 0, .10) * fr; d[:, 1] -= jaw * e["open"] * .62 * (.75 + .25 * sstep(z, .4, 1.)); d[:, 2] -= jaw * e["open"] * .12; d[:, 0] += jaw * e["jawx"] - jaw * x * .16 * e["open"]
    for sd in (-1, 1):
        sm = e["smile"] + e["smirk"] * sd; c = np.exp(-(((x - sd * F["mw"] * 1.05) / .26) ** 2 + ((y - my) / .22) ** 2)) * (z > .1); d[:, 0] += c * sd * .11 * abs(sm); d[:, 1] += c * .12 * sm
        ch = np.exp(-(((x - sd * F["x"] * 1.45) / .28) ** 2 + ((y - my - .34) / .22) ** 2)) * (z > .0); up = max(0, sm) * .8 + max(0, e["sneer"] * sd); d[:, 1] += ch * .10 * up; d[:, 2] += ch * (.09 * up + .12 * e["puff"]); d[:, 0] += ch * sd * .10 * e["puff"]
        pp = two(e["pop"])[0 if sd < 0 else 1]; br = np.exp(-(((x - sd * F["x"]) / .30) ** 2 + ((y - F["y"] - .22) / .22) ** 2)) * (z > .1); d[:, 1] += br * .16 * max(0, pp); d[:, 2] += br * .05 * max(0, pp)
    V = V + d * w[:, None]
    if e["stretch"]: st = e["stretch"]; q = V - hc; y0 = my - .75; V[:, 1] += w * np.clip(q[:, 1] - y0, 0, 9) * st; k = 1 / (1 + st) ** .6 - 1; V[:, 0] += w * q[:, 0] * k; V[:, 2] += w * q[:, 2] * k * .5
    return V

_ec = {}
def face(actor, cam, cv, W0, ppu, boil, ex, bm, drawn, hN):
    """Everything drawn on the face. Points are given on the resting face, so they stretch with the head."""
    D = actor.D; an, V, hc, kind = D["an"], actor.V, D["hc"], actor.kind; e = dict(EX0); e.update(ex); who = PEOPLE[kind]; F = who["face"]; hb = hc[:2]; old, fem = who["style"] == "old", who["style"] == "woman"
    def fill(pts, col, closed=True, n=6, bias=.6):
        P = catmull(pts, n, closed=True) if closed else np.asarray(pts, float); a = an.cast(P + hb, "z", 1, D["headtri"]); p3 = an.at(V, a)
        if np.mean(np.einsum("ij,ij->i", hN(an.at(D["R"], a)), nrm(cam.pos - p3))) < .05: return
        q = cam.proj(p3); cv.poly(q, C[col] if isinstance(col, str) else col, mask=bm, z=q[:, 2].mean(), bias=bias)
    def line(pts, w, t=12, col=INKC, n=7, **kw):
        P = catmull(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); drawn(an.cast(P + hb, "z", 1, D["headtri"]), W0 * w, col, t, eps=.16, head=True, **kw)
    def wave(a, b, sag, w, k=3, amp=.02, ph=0., t=14):
        """A soft, wandering wrinkle from a to b."""
        u = np.linspace(0, 1, 9)[:, None]; a, b = np.array(a, float), np.array(b, float); d = b - a; nn = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); P = a + d * u + nn * (sag * 4 * u * (1 - u) + amp * np.sin(u * k * 3.1 + ph)); line(P, w, t, n=4)
    pops, sq = two(e["pop"]), e["squint"]; ey, ex_ = F["y"], F["x"]
    for s in (-1, 1):
        i = 0 if s < 0 else 1; pp = pops[i]; lid = e["lid"] + sq[i]; u = .5 * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 25)); w = F["w"] * (1 - .06 * pp); h0 = F["h"] * (1 + .25 * (lid < 0) * -lid); hp = F["h"] * (1.15 + .75 * pp); m = min(1, pp * 1.4); lid = lid * (1 - min(1, pp * 1.5)) if lid < .9 else lid
        el = np.sqrt(np.maximum(0, 1 - (2 * u) ** 2)); top = (1 - m) * h0 * np.interp(u, [-.5, -.3, 0, .28, .5], [0, .72, 1, .74, 0]) + m * hp * el; bot = -(1 - m) * h0 * np.interp(u, [-.5, -.25, .1, .35, .5], [0, .55, .78, .55, 0]) * (1 - .6 * e["low"]) - m * hp * .92 * el * (1 - .5 * e["low"])
        hh = top.max(); cut = hh * (1 - 1.75 * max(lid, 0)) + (e["tilt"] * -1 + e["knit"] * (.55 + .5 * m) * (0 if fem and e["knit"] < .3 else 1)) * u * w; T = np.maximum(np.minimum(top, cut), bot + .004); X_ = ex_ * s + u * w * s; y0 = ey + e["tilt"] * .15 * np.abs(u) + (.03 * u if fem else 0)
        fill(np.r_[np.c_[X_, y0 + T], np.c_[X_, y0 + bot][::-1]], "eye", closed=False)
        ir = F["iris"] * (1 - .38 * min(1, max(0, pp))) * two(e["pupil"])[i]; ix, iy = ex_ * s + e["look"][0] * w * .30, ey + e["look"][1] * hh * .62 + .01; th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
        for r, c in ((ir, "iris"), (ir * .55, "ink")):
            if lid > .92: break
            px, py = ix + r * np.cos(th), iy + r * 1.02 * np.sin(th); uu = (px / s - ex_) / w; lo, hi = np.interp(uu, u, y0 + bot), np.interp(uu, u, y0 + T); fill(np.c_[px, np.clip(py, lo, np.maximum(hi, lo + 1e-3))], c, closed=False)
        if lid < .9: fill(np.c_[ix - .3 * ir + .017 * np.cos(th), np.minimum(iy + .3 * ir, ey + T[12] - .025) + .017 * np.sin(th)], "white", closed=False)
        line(np.r_[np.c_[X_, y0 + T][::4], [[(ex_ + .57 * w) * s, (y0[-1] if hasattr(y0, "__len__") else y0) - .02 + (.07 if fem else 0)]]] if m < .5 else np.c_[X_, y0 + T][::3], 1.9 if fem else 1.35, t=10); line(np.c_[X_, y0 + bot][(0 if m > .4 else 3):(25 if m > .4 else -1):3], .55 + .4 * m)
        if fem:
            for j, (a, l) in enumerate([(.36, .06), (.45, .085), (.53, .10)]): xx = ex_ + a * w; yy = np.interp(a, u, y0 + T) if a < .5 else ey + .01; line([(xx * s, yy), ((xx + l * .8) * s, yy + l * .75)], .9, t=6)
        ty = ey + top + .05 + .03 * (1 - max(lid, 0)); line(np.c_[X_, ty][4:22:4], .5)                      # lid fold
        if not fem:
            bagd = hh * .9 + .02                                                                            # bags
            for j in range(4 if old else 2 + (pp > .5)): wave(((ex_ - .40 * w) * s, ey - bagd - .035 - .055 * j), ((ex_ + (.50 - .05 * j) * w) * s, ey - bagd + .03 - .055 * j), -.075 * s, .58 - .09 * j, amp=.006 + .008 * old, ph=j * 2 + s)
            for j, (a, b) in enumerate([(.05, .06), (.01, -.02), (-.05, -.10)]): line([((ex_ + .62 * w) * s, ey + a), ((ex_ + (.88 + .1 * old) * w) * s, ey + b * (1 + old))], .42, t=6)
        elif e["low"] > .1 or pp > .3: wave(((ex_ - .3 * w) * s, ey - hh - .05), ((ex_ + .4 * w) * s, ey - hh - .02), -.03 * s, .45, amp=.003)
        # brow
        lift = e["brow"] + .15 * pp * .2; by = ey + max(F["h"], hh * .92) + F["bg"] + lift; k = e["knit"]; th_ = F["bt"]; ar = two(e["arch"])[i]
        c = [(.085 - .02 * k + .03 * fem, by - .13 * k), (ex_ - .08, by + .02 - .04 * k + ar * .03), (ex_ + .10, by + .055 + ar * .10), (ex_ + .24 + .02 * fem, by - .01 + ar * .04)]
        C1 = catmull(c, 6); f = np.linspace(0, 1, len(C1)); thick = th_ * (1 - .72 * f ** 1.6); jag = .012 * np.sin(np.arange(len(C1)) * 2.4) * (0 if fem else 1)
        if not old: fill(np.r_[np.c_[C1[:, 0] * s, C1[:, 1] + thick * .6 + jag], np.c_[C1[:, 0] * s, C1[:, 1] - thick * .4][::-1]], "cream" if old else "hair", closed=False)
        if not fem and not old:
            for j in range(3, len(C1) - 3, 3): line([(C1[j, 0] * s, C1[j, 1] + thick[j] * .2), ((C1[j, 0] + .035) * s, C1[j, 1] + thick[j] * .6 + .035)], .5, t=4)
        if old: _ec[(id(actor), s)] = C1 * [s, 1]
        if k > .15 or not fem:
            line([(.05 * s, ey + .20 + e["brow"]), (.065 * s, ey + .10), (.035 * s, ey + .02)], .5 + .7 * k)                                        # frown lines
            if k > .6: line([(.11 * s, ey + .26 + e["brow"]), (.12 * s, ey + .17)], .7, t=6)
    art = who["art"] or (lambda *a: None); pen_ = SimpleNamespace(line=line, fill=fill, wave=wave, e=e, F=F, pops=pops, ink=INKC); art("brow", 0, pen_)
    ny, my, nw = F["ny"], F["my"], F["nw"]; q = nw / .215
    for s in (-1, 1):
        fl = .03 * max(e["teeth"], e["knit"] * .5, e["open"]) + .03 * max(0, e["sneer"] * s); line([(.085 * q * s, ny + .02), (.17 * q * s, ny + fl), ((nw + fl) * s, ny + .055 + fl), (.18 * q * s, ny + .125 + fl)][1 if fem else 0:], .55 if fem else .85); fill([(.05 * q * s, ny - .015), (.10 * q * s, ny + .02), (.135 * q * s, ny - .005), (.09 * q * s, ny - .03)], "ink")
        fx = nw + .025 + .03 * e["smile"] + .02 * e["open"]; mc = F["mw"] * e["wide"]
        if not fem or e["teeth"] + e["open"] + max(0, e["smile"]) > .7:
            line([((nw + .01) * s, ny + .12), (max(fx + .05, mc * .9) * s, ny - .03), (max(fx + .11, mc + .05) * s, my + .05), (max(fx + .10, mc + .05) * s, my - .06)], .45 if fem else .85)
        if not fem: line([(.56 * s, .22), (.47 * s, .10), (.42 * s, -.06)], .6); line([(.60 * s, .12), (.53 * s, .02)], .45)
        art("cheek", s, pen_)
        if old:
            for j in range(4): wave((.98 * s, .30 - .16 * j), ((.66 - .02 * j) * s, .10 - .17 * j), .05 * s, .62 - .08 * j, amp=.016, ph=j + s)
            for j in range(3): wave(((.42 + .10 * j) * s, my + .10 - .02 * j), ((.34 + .10 * j) * s, my - .27 + .05 * j), .05 * s, .6 - .1 * j, amp=.014, ph=j * 2)
            for j in range(2): wave(((.17 + .06 * j) * s, ey - .10 - .05 * j), ((.24 + .07 * j) * s, ny + .17), .03 * s, .5, amp=.012, ph=j)
        if fem: fill([((.50 + .03 * math.cos(a)) * s, -.02 + .03 * math.sin(a)) for a in np.linspace(0, 5.2, 6)], C["skin_l"])
    line([(-.055, ny - .02), (0, ny - .045), (.055, ny - .02)], .5 if fem else .8); line([(.075, ey - .04), (.095, ey - .22), (.10, ny + .12)], .4 if fem else .6)
    fh = ey + max(F["h"], F["h"] * (1.15 + .75 * max(pops)) * .9 if max(pops) > .2 else 0) + .20 + e["brow"]; nf = 0 if fem and e["brow"] < .05 and max(pops) < .4 else who["wrinkles"] + (max(pops) > .5)
    for j in range(nf): wave((-.36 + .04 * j, fh + .085 * j), (.36 - .04 * j, fh + .085 * j), .02 + .05 * max(0, e["brow"] * 5) - .05 * e["knit"], .6 - .06 * j, k=4, amp=.014 + .008 * old, ph=j * 1.7)
    # mouth
    mw, o, sm, tee = F["mw"] * e["wide"], e["open"], e["smile"] * .06, e["teeth"]; sk = e["smirk"] * .05; lip = .05 if fem else .022
    if tee > 0 or o > .05:
        h1, h2 = .035 + .035 * tee + .05 * min(o, 1), .095 + .02 * tee; cy = lambda x: my + sm + sk * np.sign(x) * min(1, abs(x) / mw); U = [(-mw, cy(-mw)), (-mw * .55, my + h1), (0, my + h1 * .85), (mw * .55, my + h1), (mw, cy(mw))]; Lw = [(mw * .66, my - h2 * .88), (0, my - h2), (-mw * .66, my - h2 * .88)]
        g = 1 + lip / h1 * .7; fill([(x * (1.08 if abs(x) > .01 else 1), my + (y - my) * (g if y > my else 1 + lip / h2 * .8)) for x, y in U + Lw], "lipf" if fem else "lip"); fill(U + Lw, "mouth", bias=.61)
        if o > .25: fill([(-mw * .5, my - h2 * .86), (-mw * .2, my - h2 * .66), (mw * .2, my - h2 * .66), (mw * .5, my - h2 * .86), (0, my - h2 * .97)], "tongue", bias=.62)
        if tee > 0:
            if o < .16:
                tb = my - h2 * .80; TT = [(-mw * .88, my + sm * .8), (-mw * .5, my + h1 * .8), (0, my + h1 * .66), (mw * .5, my + h1 * .8), (mw * .88, my + sm * .8), (mw * .6, tb), (0, tb - .008), (-mw * .6, tb)]; fill(TT, "tooth", bias=.62)
                for j in range(-3, 4): xx = j * mw * .23; line([(xx, my + h1 * .72), (xx * .97, tb)], .45, t=3)
                line([(-mw * .84, my - .004 + sm * .5), (0, my - .02), (mw * .84, my - .004 + sm * .5)], .55, t=4)
            else:
                up = [(-mw * .84, my + sm * .8 + .012), (-mw * .5, my + h1 * .85), (0, my + h1 * .7), (mw * .5, my + h1 * .85), (mw * .84, my + sm * .8 + .012), (mw * .55, my - .012), (0, my - .018), (-mw * .55, my - .012)]; fill(up, "tooth", bias=.62)
                for j in range(-3, 4): xx = j * mw * .22; line([(xx, my + h1 * .75), (xx, my - .010)], .45, t=3)
                if tee > .5:
                    fill([(-mw * .56, my - h2 * .80), (0, my - h2 * .74), (mw * .56, my - h2 * .80), (mw * .5, my - h2 * .93), (0, my - h2 * .97), (-mw * .5, my - h2 * .93)], "tooth", bias=.62)
                    for j in range(-2, 3): xx = j * mw * .2; line([(xx, my - h2 * .76), (xx, my - h2 * .94)], .4, t=3)
        line(U, 1.15); line([U[-1]] + Lw + [U[0]], 1.0)
        if not fem: line([(-.10, my - h2 - .05), (0, my - h2 - .065), (.10, my - h2 - .05)], .55)
        if o > .5 and not fem:
            for s in (-1, 1): wave(((mw + .06) * s, my + .10), ((mw + .02) * s, my - .16), .04 * s, .7, amp=.006)
    else:
        lt = 1.6 if fem else 1.; yy = lambda x: my + sm * min(1, abs(x) / mw) + sk * np.sign(x) * min(1, abs(x) / mw)
        fill([(-mw * .85, yy(-mw * .85)), (-mw * .4, my + .045 * lt), (0, my + .03 * lt), (mw * .4, my + .045 * lt), (mw * .85, yy(mw * .85)), (mw * .45, my - .055 * lt), (0, my - .07 * lt), (-mw * .45, my - .055 * lt)], "lipf" if fem else "lip")
        line([(-mw, yy(-mw) - .012), (-mw * .5, my + .004 + sm * .3), (0, my - .010), (mw * .5, my + .004 + sm * .3), (mw, yy(mw) - .012)], 1.15); line([(-mw * .4, my - .065 * lt), (0, my - .08 * lt), (mw * .4, my - .065 * lt)], .6); line([(-mw * .55, my + .045 * lt), (0, my + .030 * lt), (mw * .55, my + .045 * lt)], .45)
    for s in (-1, 1): line([((mw + .01) * s, my + sm + sk * s + .03), ((mw + .035) * s, my + sm + sk * s - .03)], .7, t=5)
    if old: line([(-.16, my - .24), (0, my - .27), (.16, my - .24)], .6)
    # sweat and tears
    if e["sweat"] > 0:
        for j, (sx, sy, sz) in enumerate([(-.52, .75, 1.), (.30, .86, .8), (.60, .45, 1.1), (-.66, .2, .9), (.08, .70, .7), (-.30, -.02, .8)][:int(1 + 5 * e["sweat"])]):
            sl = (e.get("st", 0) * .16 + j * .31) % 1.; r = .042 * sz; yy_ = sy + .05 - .22 * sl; P = [(sx, yy_ + r * 2.2), (sx + r * .8, yy_ + .1 * r), (sx + r * .7, yy_ - r * .8), (sx, yy_ - r * 1.2), (sx - r * .7, yy_ - r * .8), (sx - r * .8, yy_ + .1 * r)]; fill(P, "drop"); line(P + [P[0]], .5, t=2); line([(sx - r * .3, yy_ + r * .3), (sx - r * .35, yy_ - r * .4)], .5, col=C["white"], t=2)
    if e["tear"] > 0:
        for s in (-1, 1):
            y1 = ey - F["h"] * .9; y2 = y1 - .75 * e["tear"]; x = (ex_ + .02) * s; P = [(x - .035, y1), (x + .035, y1), (x + .03 + .01 * s, (y1 + y2) / 2), (x + .055 + .03 * s, y2 + .02), (x + .03 * s, y2 - .05), (x - .05 + .03 * s, y2 + .02), (x - .025 + .01 * s, (y1 + y2) / 2)]; fill(P, "drop"); line(P + [P[0]], .5, t=2)

"""Paints the places in layers the site can slide past each other: a sky, a ground, and the things that stand on it.
python3 places.py [names]"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "inked-kit"), HERE]
import numpy as np, cv2
from PIL import Image
from inkedkit import *
from inkedkit.film import *
from inkedkit import bg
from inkedkit.bg import *
import actions
OUT = os.path.join(HERE, "..", "places"); K = .6                  # the paintings are soft, so they are kept at 60 % size
PAD = 130; TOP, BOTTOM = 120, 170                                 # spare picture for camera moves
TILE = 2400                                                       # how wide the ground is before it repeats, in frame pixels
HEARTH = (-6.6, GROUND + 1.6, -5.)
FOCUS = {"wide": (36, .75), "middle": (22, .95), "close": (15, 1.1)}

DAYTOWN = dict(sky=[(-.02, "#f7e3c0"), (.06, "#e6dcc9"), (.18, "#b9d0d8"), (.40, "#8fbcd6"), (1.0, "#5f9ac6")], ridge="#9fb0b8", ridge2="#b7bcb4", far="#d9a877", mid="#c08658", near="#8a5a44", shade="#4b4468", bush="#3f6a4c", bushl="#93a95c", tree="#5b7a68", sun="#fff0cc")
SUNSET = dict(DUSK, far="#c98c6a", mid="#9a5a4a", near="#54323f")
NHUT = dict(wall="#4f4c7c", wall_d="#1c2046", band="#8f94c0", straw="#5f6696", straw_d="#20264e", dark="#0d1026")

def box(x0, x1, y0, y1, z0, z1, paint):
    """A painted box. paint(face, u, v, w, n): face 0 front, 1 sides, 2 top; u and v in units along it."""
    V, T, A = [], [], []
    for f, q, uv in ((0, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0)]), (1, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(0, 0), (z1 - z0, 0), (z1 - z0, y1 - y0), (0, y1 - y0)]),
                     (1, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(0, 0), (z1 - z0, 0), (z1 - z0, y1 - y0), (0, y1 - y0)]), (2, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(0, 0), (x1 - x0, 0), (x1 - x0, z1 - z0), (0, z1 - z0)])):
        i = len(V); V += [(a, GROUND + b, c) for a, b, c in q]; A += [(f, u, v) for u, v in uv]; T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    return Solid(V, T, A, lambda a, w, n: paint(np.round(a[:, 0]).astype(int), a[:, 1], a[:, 2]))
def shop(x, z, w, h, wall, low, roof, door, seed, awn=None):
    """A small shop front: painted wall, a door, a counter hatch with goods, an iron roof."""
    tx = dabs(seed + 60, 4200, 1024, 20, 90, .2); c = lambda s: np.array(bgr(s), np.float32); r = np.random.default_rng(seed); goods = [c(q) for q in ("#d9482b", "#f2b632", "#2f7f86", "#f3e7cd", "#4d8a3f", "#c25a8a")]
    def front(f, u, v):
        t = (lookup(tx, u * 60 + f * 300, v * 60) - .5)[:, None]; col = c(wall) + t * 34; col[v < h * .22] = (c(low) + t * 30)[v < h * .22]; side = f == 1; col[side] *= .72
        d = (f == 0) & (np.abs(u - w * door) < 2.6) & (v < 14); col[d] = (c("#2a1f30") + t * 16)[d]; fr = (f == 0) & (np.abs(np.abs(u - w * door) - 2.9) < .35) & (v < 14.4); col[fr] = c("#5b3a2a")
        hx = w * (.68 if door < .5 else .32); hw = w * .22; hh = (f == 0) & (np.abs(u - hx) < hw) & (v > 6.4) & (v < 13.6); col[hh] = c("#33263a")
        for k, sy in enumerate((6.6, 8.9, 11.2)):                 # rows of tins and packets
            n = int(hw * 2 / 1.1)
            for i in range(n):
                gx = hx - hw + (i + .5) * 2 * hw / n; gh = r_[k][i % 12]; m = hh & (np.abs(u - gx - .12 * r_[k][(i + 5) % 12]) < .24 * r_[k][(i + 3) % 12]) & (v > sy) & (v < sy + gh); col[m] = (goods[(i * 7 + k * 3 + seed) % 6] * .92 + t * 20)[m]
        led = (f == 0) & (np.abs(u - hx) < hw + .5) & (v > 5.7) & (v < 6.4); col[led] = c("#a0673c"); s = (f == 0) & (v > h - 4.6) & (v < h - .9) & (np.abs(u - w / 2) < w * .44); col[s] = (c(low) * .9 + c("#ffffff") * .10 + t * 14)[s]
        q = s & (np.hypot((u - w / 2 + w * .30), (v - h + 2.7) * 1.1) < 1.35); col[q] = c("#f2b632"); ln = s & (np.abs(v - h + 2.7 + .22 * np.sin(u * 2.1)) < .30) & (u > w * .30) & (u < w * .84); col[ln] = c("#f3e7cd"); return col
    r_ = [[r.uniform(1.1, 1.9) for _ in range(12)] for _ in range(3)]
    def iron(f, u, v): t = (lookup(tx, u * 90, v * 40) - .5)[:, None]; col = c(roof) + t * 30; col[(u % 1.1) < .28] *= .8; col[f == 0] *= .82; return col
    def cloth(f, u, v): t = (lookup(tx, u * 60, v * 60) - .5)[:, None]; k = (np.floor(u / 1.6).astype(int) % 2 == 0)[:, None]; return np.where(k, c(awn or wall), c("#f3e7cd")) * (1. if 1 else 0) + t * 18
    o = [box(x, x + w, 0, h, z - 18, z, front), box(x - 1.2, x + w + 1.2, h, h + .9, z - 19, z + 2.6, iron)]
    if awn: o.append(box(x + w * (.68 if door < .5 else .32) - w * .27, x + w * (.68 if door < .5 else .32) + w * .27, 14.2, 15.2, z, z + 3.4, cloth))
    return o
def pole(x, z):
    def p(f, u, v): return np.tile(np.array(bgr("#5a4038"), np.float32), (len(u), 1))
    return [box(x - .28, x + .28, 0, 42, z - .56, z, p), box(x - 3.2, x + 3.2, 38, 38.7, z - .4, z, p)]

LEVEL = lambda x, z: z < -7
PLACES = {
    "village": dict(name="Village", grade=(1, 1, 1), shadow="#2a2348", land=Plain(VILLAGE, seed=3, trees=9, bushes=150, keep=lambda x, z: -150 < z < -9), period=190, things=[hut(-52, -58, seed=0, door=.5), hut(34, -74, seed=1, door=-.4), hut(96, -104, seed=2, door=-.2), hut(-8, -128, seed=3, door=.1)]),
    "town": dict(name="Shops", grade=(1, 1, 1), shadow="#33294a", land=Plain(DAYTOWN, seed=17, trees=8, bushes=46, keep=lambda x, z: -14 < z < -8 or z < -60), period=170,
                 things=[shop(-78, -34, 30, 25, "#3f9a8c", "#1d5560", "#9a8f86", .24, 1, "#d9482b"), shop(-45, -34, 26, 22, "#e6b44a", "#b5562d", "#8a7f7c", .74, 2), shop(-16, -34, 32, 26, "#d9694a", "#7b2140", "#a39a90", .24, 3, "#2f7f86"), shop(19, -34, 25, 22.5, "#8fb7cf", "#2f56a6", "#8d7a70", .74, 4), shop(47, -34, 38, 25, "#efe0c0", "#4d8a3f", "#9a8f86", .22, 5, "#f2b632"), pole(16.6, -26), pole(88, -27)]),
    "lake": dict(name="Lakeside", grade=(1., .93, .90), shadow="#231a3a", land=Plain(SUNSET, seed=31, sun_az=(-.13, .16), trees=0, bushes=70, ridge=.6, keep=lambda x, z: -13 < z < -5, water=lambda x, z: (-z - 17) * .6), period=190, wave=(-17,), things=[]),
    "plain": dict(name="Open plain", grade=(1.02, .97, .92), shadow="#2a1a40", land=Plain(GOLDEN, seed=12, sun_az=(.12, .20), trees=13, bushes=210, keep=lambda x, z: -190 < z < -7), period=190, things=[]),
    "night": dict(name="Night", grade=(.66, .74, 1.02), shadow="#070a1c", land=Plain(NIGHT, seed=15, moon=(-.13, .29), stars=True, trees=8, bushes=130, keep=lambda x, z: -150 < z < -8), period=190, things=[hut(-46, -66, seed=5, door=.5, pal=NHUT), hut(44, -86, seed=6, door=-.3, pal=NHUT)]),
    "home": dict(name="Inside a hut", grade=(1.06, .84, .68), shadow="#1a0c18", room=True),
}

def webp(name, im, q=82):
    os.makedirs(OUT, exist_ok=True); im = np.clip(np.round(im * 255), 0, 255).astype(np.uint8); m = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA if im.shape[2] == 4 else cv2.COLOR_BGR2RGB); Image.fromarray(m).save(f"{OUT}/{name}.webp", quality=q, method=6, alpha_quality=90); return os.path.getsize(f"{OUT}/{name}.webp") // 1024
def moved(cam, dx, dy): c = Cam((0, 0, 0), (0, 0, -1), 45); c.pos, c.R, c.f, c.shift = cam.pos, cam.R, cam.f, (dx, dy); return c
def canvas(cam, draw_, x0, x1, y0, y1):
    """A picture larger than the frame, painted one frame at a time."""
    o = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for y in range(y0, y1, H):
        for x in range(x0, x1, W):
            im = draw_(moved(cam, -x, -y)); h, w = min(H, y1 - y), min(W, x1 - x); o[y - y0:y - y0 + h, x - x0:x - x0 + w] = im[:h, :w]
    return o
small = lambda im: cv2.resize(im, None, fx=K, fy=K, interpolation=cv2.INTER_AREA)
def cutout(paint, cam, P, pad):
    """Something painted over the picture, on its own with see-through edges. P: its points."""
    q = cam.proj(P); x0, y0 = np.floor(q[:, :2].min(0)).astype(int) - pad; x1, y1 = np.ceil(q[:, :2].max(0)).astype(int) + pad; y0, y1 = max(y0, -TOP), min(y1, H + BOTTOM)
    if x1 - x0 < 6 or y1 - y0 < 6: return None
    a = canvas(cam, lambda c: paint(np.zeros((H, W, 3), np.float32), c), x0, x1, y0, y1); b = canvas(cam, lambda c: paint(np.ones((H, W, 3), np.float32), c), x0, x1, y0, y1); al = np.clip(1 - (b - a).mean(2, keepdims=True), 0, 1); return x0, y0, np.concatenate([np.where(al > .003, a / np.maximum(al, .003), 0), al], 2)
def atlas(items):
    """Packs cut-outs on one sheet. items: (picture, z, x)."""
    items = sorted(items, key=lambda i: -i["im"].shape[0]); wd = max(900, max(i["im"].shape[1] for i in items) + 2); x = y = row = 0; at = []
    for i in items:
        h, w = i["im"].shape[:2]
        if x + w + 2 > wd: x, y, row = 0, y + row + 2, 0
        i["u"], i["v"] = x, y; x += w + 2; row = max(row, h)
    o = np.zeros((y + row, wd, 4), np.float32)
    for i in items: h, w = i["im"].shape[:2]; o[i["v"]:i["v"] + h, i["u"]:i["u"] + w] = i["im"]
    return o, items

def big_room(**k):
    """The kit's hut, wide enough for our cameras to stand inside."""
    from inkedkit import room; room.R0, room.WALL = 43., 30.; return room.Room(**k)
def make(key):
    P = PLACES[key]; info = dict(name=P["name"], grade=P["grade"], shadow=P["shadow"], frames={})
    for fr, cam in actions.FRAMES.items():
        foc, bl = FOCUS[fr]; hor = int(round(cam.proj(cam.pos[None] + np.array([[0, 0, -1e6]]))[0, 1])); tag = f"{key}-{fr}"; F = dict(horizon=hor, pad=PAD, top=TOP, bottom=BOTTOM, k=K); info["frames"][fr] = F
        if P.get("room"):
            room = big_room(fire=HEARTH, door=.42, hang="luo"); im = canvas(cam, lambda c: room.render(c, focus=foc, blur=bl), -PAD, W + PAD, -TOP, H + BOTTOM); print(tag, webp(tag, small(im))); F["still"] = f"{tag}.webp"; continue
        L = P["land"]; huts, L.huts = L.huts, []; bushes, L.b = L.b, []
        sky = canvas(cam, lambda c: L.render(c, focus=foc, blur=bl), -PAD, W + PAD + 160, -TOP, hor + 40); print(tag, "sky", webp(tag + "-sky", small(sky))); F["sky"] = f"{tag}-sky.webp"
        tr, L.tr = L.tr, []; az, mo = L.az, L.moon; ov = 420; g = canvas(cam, lambda c: L.render(c, focus=foc, blur=bl), -TILE // 2, TILE // 2 + ov, hor - 6, H + BOTTOM); a = np.linspace(0, 1, ov)[None, :, None].astype(np.float32); a = a * a * (3 - 2 * a); g[:, :ov] = g[:, :ov] * a + g[:, TILE:] * (1 - a); g = g[:, :TILE]; L.tr = tr
        print(tag, "ground", webp(tag + "-ground", small(g))); F["ground"] = f"{tag}-ground.webp"; F["groundTop"] = hor - 6; F["tile"] = TILE
        if P.get("wave"): F["wave"] = int(round(cam.proj(np.array([[0, GROUND, P["wave"][0] - 3.]]))[0, 1]))
        coc = lambda d: bl * 26. * abs(1 / max(d, 3.) - 1 / foc) * foc / 6; pal = {k: np.array(bgr(v), np.float32) for k, v in L.pal.items() if isinstance(v, str)}; items = []; per = P["period"]
        for t in P["things"]:
            V = np.concatenate([s.V for s in t]); x = float(V[:, 0].mean()); z = float(V[:, 2].max()) if key == "town" else float(V[:, 2].mean()); W0_ = [Solid(s.V - [x, 0, 0], s.T, s.A, s.paint) for s in t]
            if key != "town":                                     # huts find their colours from where they stand
                class Sh(Solid): pass
                W0_ = []
                for s in t: q = Solid(s.V, s.T, s.A, s.paint); W0_.append(q)
                cx = Cam(cam.pos + [x, 0, 0], cam.pos + [x, 0, 0] + cam.R[2], 45); r = cutout(lambda im, c: paint3d(im, c, W0_, pal, coc), cx, V, int(coc(cam.pos[2] - z) * 3) + 6)
            else: r = cutout(lambda im, c: paint3d(im, c, W0_, pal, coc), cam, V - [x, 0, 0], int(coc(cam.pos[2] - z) * 3) + 6)
            if r: items.append(dict(im=small(r[2]), dx=r[0] - W / 2, y=r[1], x=x, z=z))
        rng = np.random.default_rng(5); keep = [b for b in bushes if abs(b[0]) < per / 2]
        for x, z, sz, i_, tone, fl in keep:
            d = cam.pos[2] - z; k = cam.f / d; wpx = sz * 1.9 * k; hpx = wpx * 240 / 420
            if d < 16 or wpx < 14 or wpx > 1000: continue
            hz = np.clip(d / 240, 0, .75); warm = tone < .30; ca, cb = (pal["mid"] * .75, pal["far"]) if warm else (pal["bush"], pal["bushl"]); ca, cb = ca * (1 - hz) + pal["mid"] * hz, cb * (1 - hz) + pal["mid"] * hz; b = max(.5, coc(d))
            def one(im, c): q = im * 255; bush(q, c.proj(np.array([[0, GROUND, z]]))[0], wpx, hpx, i_, fl, b, ca, cb); return q / 255
            w = wpx / k / 2; r = cutout(one, cam, np.array([[-w, GROUND, z], [w, GROUND + hpx / k, z], [w, GROUND - .08 * hpx / k, z]]), int(b * 3) + 5)
            if r: items.append(dict(im=small(r[2]), dx=r[0] - W / 2, y=r[1], x=x, z=z))
        L.b, L.huts = bushes, huts
        if items:
            sheet, items = atlas(items); print(tag, "things", len(items), sheet.shape, webp(tag + "-things", sheet)); F["things"] = f"{tag}-things.webp"; F["period"] = per
            F["items"] = [[i["u"], i["v"], i["im"].shape[1], i["im"].shape[0], round(i["x"], 2), round(cam.pos[2] - i["z"], 2), round(i["dx"], 1), int(i["y"])] for i in sorted(items, key=lambda i: i["z"])]
        F["f"] = round(cam.f, 1); F["up"] = round(float(cam.pos[1] - GROUND), 3)
    json.dump(info, open(f"{OUT}/{key}.json", "w"), separators=(",", ":"))
if __name__ == "__main__":
    for k in (sys.argv[1].split(",") if len(sys.argv) > 1 else PLACES): make(k)

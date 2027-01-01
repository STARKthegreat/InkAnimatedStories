"""The film: a story's shots and times, the people and things in a shot, and how one frame is put together."""
import sys, os, math, functools, json
from types import SimpleNamespace
import numpy as np, cv2
from . import draw, cow, bg, acting
from .draw import *
from .bg import *
from .acting import *
from .bits import *
FPS = 30
SHOT = {}                                                       # number -> function(t, c) returning a scene
def shot(n):
    def d(f): SHOT[n] = f; return f
    return d
STORY = SimpleNamespace(folder=".", title="", cuts=[0.], whip=set(), dissolve=set(), captions=[], notes=[], words=None, sound=None, font=None, stroke="#170b08", fill="#ffe21a")
def story(folder, title, lengths=None, cuts=None, whip=(), dissolve=(), captions=1475, words=None, sound=None, font=None, notes=(), **look):
    """Everything about one film that is not a drawing. Call it once, before the shots.
    lengths   seconds of each shot; or cuts: the time every shot starts, then the end of the film
    whip, dissolve   numbers of the shots that come in with a whip pan or a short dissolve
    captions  height of the caption's middle in pixels (0 = top, 1920 = bottom): one number, or one for each shot
    words     json list of {"w", "raw", "s", "e"}: word, word as printed, start, end. Captions and mouths follow it
    sound     the finished mix; font: a .ttf, .otf or .woff file. Paths are relative to `folder`
    notes     words on the picture that the narrator does not say: (start, end, text, height) and a letter size if 76 is wrong, in seconds and pixels"""
    s = STORY; folder = os.path.abspath(folder); path = lambda p: p and os.path.join(folder, p); s.folder, s.title = folder, title
    s.cuts = list(cuts) if cuts else [0.] + [float(x) for x in np.round(np.cumsum(lengths), 6)]; s.whip, s.dissolve = set(whip), set(dissolve); n = len(s.cuts) - 1
    s.captions = list(captions) if hasattr(captions, "__len__") else [captions] * n; s.notes = list(notes); s.words, s.sound, s.font = path(words), path(sound), path(font); s.__dict__.update(look)
    if len(s.captions) != n: raise ValueError(f"{n} shots but {len(s.captions)} caption heights")
    acting.WORDS[:] = [(w["s"], w["e"], w["w"]) for w in json.load(open(s.words))] if s.words else []; return s
def shots(): return range(1, len(STORY.cuts))
def start(n): return STORY.cuts[n - 1]                         # film time of shot n's cut: say(start(4) + t) moves a mouth in shot 4
def dur(n): return STORY.cuts[n] - STORY.cuts[n - 1]
def f0(n): return int(math.ceil(STORY.cuts[n - 1] * FPS - 1e-6))  # first film frame of shot n
def end(): return int(math.floor(STORY.cuts[-1] * FPS + 1e-6))      # number of frames in the film
def span(n): return f0(n), f0(n + 1) if n + 1 < len(STORY.cuts) else end()

@functools.lru_cache(None)
def actor(look): return Actor(look)
def plume_fan(p, spec=1):
    """The plumes as plain shapes, for shadows only."""
    o = []
    for a, l, *_ in draw.plumes(spec):
        d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0]); n = np.array([d[1], -d[0], 0]); b = np.array([.75 * math.sin(math.radians(a)), 1.25, -.1]); V = [b] + [b + d * l * u + n * w * sg for sg, us in ((1, (.35, .7, .92)), (-1, (.92, .7, .35))) for u, w in ((u, {.35: .26, .7: .36, .92: .22}[u]) for u in us)]; o.append(Mesh(np.array([p.at("head", v) for v in V]), np.array([[0, i, i + 1] for i in range(1, 6)]), np.zeros(5, int), "ear"))
    return o
class Fig:
    """One person in a scene."""
    def __init__(s, look, act, ex=None, sk=None, extra=(), lw=1., blur=0., sway=None, tone=None, grade=None, cracks=None, group=None, shadow=True, sdir=None, after=None, locks=(), z=None, bare=False, sprites=True, shade=1., fleece=1.2):
        s.look, s.p, s.ex, s.sk, s.extra, s.lw, s.blur, s.sway, s.tone, s.grade, s.cracks, s.group, s.shadow, s.sdir, s.after, s.locks, s.z, s.bare, s.sprites, s.shade, s.fleece = look, act.p if isinstance(act, Act) else act, ex or {}, sk or look, extra, lw, blur, sway, tone, grade, cracks, group, shadow, sdir, after, locks, z, bare, sprites, shade, fleece
        if not hasattr(s.p, "Rg"): s.p.solve()
    def prep(s, skirts): s.actor = actor(s.look); s.skirt = None if s.bare else skirts.setdefault(s.sk, garment(s.look, seed=sum(map(ord, s.sk)) % 17)); s.ms = s.actor.meshes(s.p, s.skirt, s.extra, s.ex); s.V = s.actor.V; s.sm = s.ms + (plume_fan(s.p, s.actor.L["plumes"]) if s.actor.L.get("plumes") else []); return s
    def pos(s): return s.p.P["root"]
    def head(s): return s.p.at("head", (0, .6, 0)) + np.array([[-2.6, -1, 0], [2.6, -1, 0], [0, 3.9, 0], [0, 1, -3], [0, 1, 3]])
    def draw(s, cam, boil, k, sc=None, others=()):
        s.actor.V = s.V; return render(s.actor, s.p, cam, s.ex, s.skirt, (), boil, s.lw, s.sdir, s.sprites, k, s.sway or (0., 0.), s.tone, s.grade, sc, s.ms, others, s.cracks, s.shade, s.after, s.locks, s.fleece)
class Cow:
    def __init__(s, p, coat=0, seed=0, lw=.95, blur=0., grade=None, eye=1., group=None, sdir=None, shadow=True): s.p, s.coat, s.seed, s.lw, s.blur, s.grade, s.eye, s.group, s.sdir, s.shadow, s.z = p, coat, seed, lw, blur, grade, eye, group, sdir, shadow, None
    def prep(s, skirts): s.ms = cow.cow_meshes(s.p, s.coat, s.seed); return s
    def pos(s): return s.p.P["body"]
    def head(s): return s.p.V[:4]
    def draw(s, cam, boil, k, sc=None, others=()): return cow.draw_cow(s.p, cam, s.coat, s.seed, boil, s.lw, s.eye, others, ms=s.ms, scale=k, sc=sc, grade=s.grade, shadow_dir=s.sdir)
class Obj:
    """A prop: meshes plus optional drawing on top."""
    def __init__(s, ms, at=None, marks=None, lw=1., blur=0., grade=None, tone=None, group=None, sdir=None, shadow=True, back=None, z=None, shade=1., extra=None): ms = [q for m in ms for q in (m if isinstance(m, list) else [m])]; s.ms, s.at, s.marks, s.lw, s.blur, s.grade, s.tone, s.group, s.sdir, s.shadow, s.back, s.z, s.shade, s.ext = ms, np.asarray(at if at is not None else np.mean([m.V.mean(0) for m in ms], 0), float), marks, lw, blur, grade, tone, group, sdir, shadow, back, z, shade, extra
    def prep(s, skirts): return s
    def pos(s): return s.at
    def head(s): return s.ext if s.ext is not None else s.ms[0].V[:1]
    def draw(s, cam, boil, k, sc=None, others=()): return render_obj(s.ms, cam, s.at, s.lw, boil, s.marks, s.sdir, s.tone, s.grade, k, sc, others, extra=s.ext, shade_k=s.shade, back=s.back)

def stage(im, cam, items, skirts, boil=0., k=2, light=None, shadow=None, mid=None):
    """Shadows first, then figures from far to near. Items that share a group are sorted per pixel by depth."""
    [i.prep(skirts) for i in items]; sh = [m for i in items if i.shadow for m in getattr(i, "sm", i.ms)]
    if light is not None and sh: im = cast(im, cam, [m.V for m in sh], [m.T for m in sh], light, **(shadow or {}))
    if mid: im = mid(im, cam)                                    # drawn on top of the shadows, behind the figures
    dz = lambda i: i.z if i.z is not None else float(np.dot(i.pos() - cam.pos, cam.R[2])); G = {}
    for i in items: G.setdefault(i.group or id(i), []).append(i)
    for g in sorted(G.values(), key=lambda g: -np.mean([dz(i) for i in g])):
        if len(g) == 1:
            i = g[0]; cv = i.draw(cam, boil, k)
            if cv is not None: im = put(im, cv, i.blur)
            continue
        box = crop_box(cam, [m for i in g for m in i.ms], 14, np.concatenate([i.head() for i in g]))
        if box is None: continue
        scs = []
        for i in g: sc = Scene(cam, k, box); [sc.add(m) for m in i.ms]; scs.append(sc)
        Z = [sc.zb.copy() for sc in scs]; ppu = cam.f / max(1, np.mean([dz(i) for i in g])); grow = max(3, int(1.3 * k * np.clip(4.6 * (ppu / 120) ** .42, 1.5, 8.5) * .5)) | 1
        for j, sc in enumerate(scs):
            o = np.minimum.reduce([Z[q] for q in range(len(g)) if q != j]); sc.occlude(o, grow)
        for j in sorted(range(len(g)), key=lambda j: -dz(g[j])):
            cv = g[j].draw(cam, boil, k, scs[j], [m for q in range(len(g)) if q != j for m in g[q].ms])
            if cv is not None: im = put(im, cv, g[j].blur)
    return im

CTX = {}
def render_shot(n, f, k=2):
    """Frame f of shot n (float 0..1 image)."""
    c = CTX.setdefault(n, dict(skirts={}, last=None)); fn = SHOT[n]; cloth_ = lambda S: [i.prep(c["skirts"]) for i in S["items"] if isinstance(i, Fig)]
    if c["last"] != f - 1:                                       # let the cloth settle, so any frame can start a batch
        for q in filter(None, c["skirts"].values()): q.prev = None
        for g in range(max(0, f - 5), f) if f else [0, 0, 0]: cloth_(fn(g / FPS, c))
    c["last"] = f; t = f / FPS; S = fn(t, c); im = S["bg"](S["cam"]).astype(np.float32)
    if S.get("pre"): im = S["pre"](im, S["cam"])
    im = stage(im, S["cam"], S["items"], c["skirts"], (f // 3) * .9, k, S.get("light"), S.get("shadow"), S.get("mid"))
    if S.get("post"): im = S["post"](im, S["cam"])
    return im

def whip(im, px):
    k = max(3, int(px)) | 1; return cv2.blur(im.astype(np.float32), (k, 1), borderType=cv2.BORDER_REPLICATE)
def cut_of(F):
    n = 1
    while n < len(STORY.cuts) - 1 and F / FPS >= STORY.cuts[n] - 1e-6: n += 1
    return n
def film_frame(F, k=2):
    """Film frame F, with its whip pan or dissolve if the story asks for one."""
    n = cut_of(F); im = render_shot(n, F - f0(n), k)
    if n in STORY.dissolve and F - f0(n) < 6: a = (F - f0(n) + 1) / 7; im = render_shot(n - 1, F - f0(n - 1), k) * (1 - a) + im * a
    if n + 1 in STORY.whip and f0(n + 1) - F <= 2: im = whip(im, {2: 70, 1: 170}[f0(n + 1) - F])
    if n in STORY.whip and F - f0(n) < 3: im = whip(im, (190, 100, 40)[F - f0(n)])
    return finish(im, F)

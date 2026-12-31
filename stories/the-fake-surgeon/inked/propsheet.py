"""One tile of the prop sheet: propsheet.py 0..11 out.png"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "inked-kit")]
from props import *
n, out = int(sys.argv[1]), sys.argv[2]; cam = Cam((0, 1.5, 24), (0, 0, 0), 38); I = np.eye(3); af = {}
def pr(m, q, **k): return Obj([m], marks=printed((m, q)), shadow=False, **k)
def flat(q, w, h, R=euler(-6, 14, 4)): return [pr(card((0, 0, 0), w, h, R, .5), q())]
def B(): o, p = book((0, -1, 0), euler(-50, 0, 0), .95, 1., flips=(.35, .7)); return [Obj(o, marks=printed(*p), shadow=False)]
def head(look, f):
    a = Act(actor(look), 0, 0, 14); a.torso(); a.stand(); a.done(); global cam; h = a.p.P["head"]; cam = Cam(h + [0, 0, 15], h + [0, .3, 0], 38); return [Who(look, a, {}, 0., extra=f(a.p) if f else [])]
TILES = [lambda: flat(news_tex, 9, 12), lambda: flat(xray_tex, 9, 11), lambda: flat(diploma_tex, 9.6, 7.2) + [pr(card((0, -5.8, 1), 7, 2.8), badge_tex())], lambda: flat(wire_tex, 9.5, 7), B,
         lambda: [Obj(syringe((-2.2, 0, 0), (.3, 1, .1), .8), shadow=False), Obj(syringe((2., 0, 0), (-.1, 1, .1), 1.9, up=Z), shadow=False)], lambda: [Obj(pliers((-1.6, -1, 0), (.1, 1, .1), .5, 1.5, up=Z), shadow=False), Obj(tooth((2.6, 2, 1), euler(0, 10, 14), 1.8), shadow=False), Obj(hammer((3.0, -4, 0), (.3, 1, 0), 1., up=Z), shadow=False)],
         lambda: [Obj(heart((0, 2.6, 0), 3., euler(0, 12, 6)), shadow=False), Obj(cuffs((0, -3.5, 0), .3, 1.5), shadow=False)], lambda: [Obj(suitcase((0, 5, 0), euler(0, 14, 0), 1.2), shadow=False)], lambda: [Obj(mug((-3, 0, 0), -18, 1.7), shadow=False), Obj(plate((2.4, -4, 0), 1.7), shadow=False)],
         lambda: head("tar1", phones) , lambda: head("boy", None)]
it = TILES[n](); im = np.full((H, W, 3), np.array([(.74, .88, .97), (.93, .86, .70), (.80, .90, .80)][(n + n // 6) % 3]), np.float32); im = stage(im, cam, it, {}); cv2.imwrite(out, (cv2.resize(im[240:1680], (405, 540), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype(np.uint8))

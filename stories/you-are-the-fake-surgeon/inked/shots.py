"""The shots drawn for this film."""
from eyes import *
TOP = G + 9.2
def patient(t, chin=0., ex=None, look="hurt1"):
    """The soldier on his back along the table, his head away from us, lifting his face to look at us."""
    b = math.sin(t * 5); a = supine(look, 0, TOP, -1.6, 180, t, 2 * b, (26 + chin + 2 * b, -10 + 5 * math.sin(t * 2.6), 5), (.2, 0.))
    for S in "LR": a.hand(S, (.30, .12, .92), (1, .3, -.2), (-.15, -.12, 1), (.1, 1, .15), (20, 26, 30, 36), 4, (12, 6))
    a.done(); return a
def tremble(t, k=1.): return lambda q: k * (.065 * math.sin(t * 61 + q) + .05 * math.sin(t * 43 + 2 * q))
def table(): return Obj(optable(0, 0, 90) + [box((0, TOP, 6.6), (5.2, 1.0, 4.6), "sheet", taper=.82)], group="t")
BACK = (-.3, .5, -.8)                                             # which way the back of the fist looks: at us
def knife(a, v, p, f, tr, k=.62):
    """The scalpel in his right fist, as he sees it. Returns its meshes and its tip."""
    P = v.at(p[0] + tr(3), p[1] + tr(4), p[2]); f = nrm(v.to(*f) + V3(tr(0), tr(1), tr(2)) * .7); n = nrm(v.to(*BACK) - f * np.dot(v.to(*BACK), f)); d = np.cross(n, f); q = a.p; k_ = np.linalg.norm(q.b.head["finger3-1.R"] - q.b.head["wrist.R"])
    q.arm("R", P - d * k_ * 1.02 + n * k_ * .30, a.L2W("R", (1, -.45, .1)), q.hand_R("R", d, n)); q.fingers("R", (60, 66, 70, 74), 0, (38, 26)); a.done()
    d, n = (q.Rg["wrist.R"] @ e for e in q.hand_rest("R")); f = np.cross(d, n); P = q.P["wrist.R"] + d * k_ * 1.02 - n * k_ * .30; up = v.to(0, .6, -.8); return scalpel(P + f * .5, f, up, k), tip(P + f * .5, f, up, k)      # the knife hangs from the hand, so they cannot part

@shot(1)
def s1(t, c):
    """Our own hands, and the knife in one of them will not keep still."""
    T = dur(1); b = patient(t); u = ease(t, 0, .5); tr = tremble(t)
    eye = V3(*path(t, (0, 5.6, G + 20.5, -7.6), (.5, 1.9, G + 19.4, -5.6), (T, .9, G + 18.4, -4.4))); look = V3(*path(t, (0, 3.5, G + 12., -1.), (.5, .2, G + 10.6, 2.4), (T, .1, G + 10.8, 2.9))); cam = cam_(eye, look, 60, t, float(path(t, (0, -26.), (.5, 6.), (T, -4.))[0]), .5); v = View(cam); a = body(cam, t)
    m, q = knife(a, v, (.42, -1.75 - 2.2 * (1 - u), 5.2), (-.30, .74, .60), tr); v.hand(a, "L", (-1.3 + tr(5), -2.2 - 2.2 * (1 - u) + tr(6), 5.2), (.25, .85, .45), (.35, -.45, .8), curl=(14, 18, 24, 32), spread=12, thumb=(12, 6)); a.done(); w = max(0., 1 - t / .2)
    return scene(cam, sickbay(), [table(), Who("hurt1", b, blink(dict(JOY, brow=.06, knit=-.45, look=(0, .4)), t, .9), t, group="t"), Mine(a, cam, t, extra=m)], t, focus=11, post=seen(t, lambda im, cam: smear(glint(im, cam, q, max(0, math.sin(t * 9)) ** 6, .5), 50 * w, 30 * w)))

@shot(2)
def s2(t, c):
    """He looks up at us and trusts us completely, while the room leans with the sea."""
    T = dur(2); b = patient(t, 6); up = pop(t, .35, .65); b.hand("R", (.04, -.10 + .40 * up, .58 - .26 * up), (1, -.3, .3), (-.55, .6, .6), (.85, .42, .35), (78, 84, 86, 88), 0, (-34, -12)); b.done(); h = b.p.P["head"]; tr = tremble(t); lean = 14 * math.sin(t * 2.7 - .5)
    eye = h + V3(*path(t, (0, 2.0, 9.4, -7.6), (.6, 1.2, 8.0, -6.4), (T, .4, 7.2, -5.6))); cam = cam_(eye, h + V3(.1, -.5, -.6), 52, t, lean, .5); v = View(cam); a = body(cam, t)
    m, q = knife(a, v, (1.30, -3.1 + .1 * math.sin(t * 5), 5.2), (-.08, .50, .62), tr); a.hand("L", (.2, -.9, .1)); a.done()
    return scene(cam, sickbay(), [table(), Who("hurt1", b, blink(dict(JOY, smile=.8, teeth=.7, brow=.07, knit=-.45, look=(.2 * math.sin(t * 3), .3)), t, .75), t, group="t"), Mine(a, cam, t, extra=m)], t, focus=10, post=seen(t, lambda im, cam: glint(im, cam, q, math.exp(-((t - 1.) / .09) ** 2), .6)))

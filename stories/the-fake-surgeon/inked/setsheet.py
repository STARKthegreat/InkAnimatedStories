"""One tile of the set sheet: setsheet.py 0..11 out.png"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "inked-kit")]
from sets import *
n, out = int(sys.argv[1]), sys.argv[2]; t = .55
CALM = dict(lid=.36, smile=.35, smirk=.15, brow=.02); PANIC = dict(pop=(1., 1.), brow=.14, knit=-.9, smile=-.6, open=.75, teeth=.5, sweat=1., pupil=.6)
def man(look, x, z, yaw, ex=CALM, pose=0):
    a = Act(actor(look), x, z, yaw); a.torso(.15 if pose else -.1, 0, 0, (0, 0, 0), (0, 0, 0), (2, 0, 3)); a.stand()
    for q in "LR": a.hand(q, (.26, -.90, .06), (.9, -.2, -1), (.05, -1, .15), (1, .1, .2), (14, 20, 26, 32), 3, (18, 8)) if pose != 1 else a.hand(q, (.10, .02, .62), (1, -.8, -.3), (-.15, 1, .05), (-.2, -.1, 1), (4, 6, 10, 16), 15, (4, 2))
    return Who(look, a, ex, t)
O = lambda ms, **k: Obj(ms, **k)
def T0(): return sickbay(), Cam((3, 5.5, 30), (0, 1.8, 0), 48), [O(optable(0, 4.)), man("demara", -1, -3, 6), man("aide", 10., 2, -20), lamp(t), O(trolley(-11., 1, 20))], {}
def T1(): return sickbay(), Cam((0., .4, 7.5), (.3, 10.5, -1.2), 66, roll=-5), [man("demara_mask", 0, -1.5, 0), lamp(t, (1.5, 15.7, -4.6), 1.6)], {}
def T2(): return cabin(), Cam((-1, 5, 21), (0, 1.5, 0), 52), [O(cot(5.6, -4., 90, l=15.)), O(desk(-5, -5.6, 0, (9., 7.6, 5.))), man("demara", 0, 1, -8, PANIC, 1), lamp(t, (3.2, 14.7, -1), 4.6)], {}
def T3(): return wardroom(), Cam((0, 8, 29), (0, .5, 0), 50), [O([box((0, G + 6.6, 3), (26, .9, 9), "woodl"), box((0, G, 3), (3, 6.6, 3), "woodk")]), man("demara_navy", 0, -5, 0), man("captain", -11, -2, 30), man("tar2", 11, -2, -30), lamp(t, (0, 15.7, 2), 4.8)], {}
def T4(): return radio(), Cam((3, 5, 25), (0, 1.5, 0), 50), [O(desk(0, -6.5, 0, (22, 7.4, 5))), man("tar3", 1, 1, 15, dict(PANIC, open=.3)), lamp(t, (0, 14.7, 2.), 4.6)], {}
def T5(): return deck(), Cam((8, 6, 27), (0, 2.4, -4), 50, roll=2), [O(rail()), O([buoy(9, G + 6.4, -16.6)]), man("captain", -7, 0, 20), man("demara", 5, -2, -10)], dict(light=(-.45, .8, .45))
def T6(): return Ocean(), Cam((34, 9, 128), (3, 7, 0), 46, roll=-2), [O(ship(t, yaw=-24), at=(0, 0, 0), shadow=False)], {}
def T7(): return office(), Cam((0, 6, 32), (0, 2.8, 0), 52), [O(desk(-11, 3, 24, (11, 7.6, 5.5))), man("demara_civ", 1.5, -6, 0), man("clerk", -10, -2.5, 30)], {}
def T8(): return clinic(), Cam((4, 6, 28), (0, 2.6, 0), 52), [O(cot(7.5, -3, 0, "blank", 6.4, 14.)), man("cyr", -4, 0, 160)], dict(post=None)
def T9(): return kitchen(), Cam((2, 6, 25), (0, .4, 0), 50), [O(round_table(0, 2)), O(chair(0, -5, 0)), O(chair(10.5, -1, -60))], {}
def T10(): return border(), Cam((3, 9, 34), (0, 2., 0), 52), [O(hut(-14, -8, 14)), O(gate(-6, .75)), man("guard1", -8, 1, 20), man("demara_civ", 0, 3, 0, dict(knit=-.8, smile=-.5, brow=.05)), man("guard2", 8, 1, -20)], dict(light=(-.45, .8, .45))
def T11(): return sickbay(), Cam((-9, 6, 26), (4, 2, -4), 52, roll=2), [O(cot(7, -7, 90, l=16)), O(cot(-4, -8, 90, "redp", l=16)), man("hurt1", -12, 0, 20, dict(smile=.8, teeth=.8, open=.2)), man("hurt3", 10, 6, -25, dict(smile=.7, teeth=.8, open=.2)), man("demara", 0, 4, 0)], dict(out="dawn")
place, cam, items, k = [T0, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11][n](); im = place.render(cam, t=t, out=k.get("out")); im = stage(im, cam, items, {}, light=k.get("light"))
for i in items:
    if getattr(i, "shade", 1) == 0.: im = halo(im, cam, i.at)
if n == 10: im = flakes(im, cam, t)
s = int(sys.argv[3]) if len(sys.argv) > 3 else 540; cv2.imwrite(out, (cv2.resize(im, (s, s * 16 // 9), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype(np.uint8))

"""The last card: this actually happened in 1951."""
from eyes import *
from PIL import Image, ImageDraw, ImageFont
_font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "fredoka700.woff"); _pics = {}
def lettering(text, size, fill):
    """Caption lettering, heavier: a thick dark outline and a drop shadow."""
    if text not in _pics:
        f = ImageFont.truetype(_font, size); e = size // 10; b = f.getbbox(text, stroke_width=e); im = Image.new("RGBA", (int(b[2] - b[0]) + 30, int(b[3] - b[1]) + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for dy, c in ((13, (23, 11, 8, 255)), (0, fill)): d.text((15 - b[0], 12 - b[1] + dy), text, font=f, fill=c, stroke_width=e, stroke_fill=(23, 11, 8, 255))
        _pics[text] = np.asarray(im).astype(np.float32)[..., [2, 1, 0, 3]] / 255
    return _pics[text]
def stick(im, pic, x, y, k=1., turn=0., a=1.):
    """Lay a picture on the frame, centred on x, y, scaled and turned."""
    if a <= 0: return im
    h, w = pic.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), turn, k); M[:, 2] += [x - w / 2, y - h / 2]; q = pic.copy(); q[..., :3] *= q[..., 3:]; q = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR) * a
    return im * (1 - q[..., 3:]) + q[..., :3]
HIT = .10                                                          # the stamp sound in the mix lands here
@shot(55)
def s55(t, c):
    """HMCS Cayuga at sea in the evening. The words land with a stamp; the ship sails on under them."""
    j = math.exp(-max(t - HIT, 0) * 7) if t >= HIT else 0.; k = path(t, (0, 0.), (1.2, .55), (3.1, 1.))[0]; at = V3(-9 + 5.5 * t, SEA_Y, 0)
    x = at[0] + 3; cam = Cam((x + 62 - 26 * k, 1 + 8 * k, 118 - 4 * k), (x, 23 - 1.5 * k, 0), 47, roll=-2 + 3 * k + 1.2 * j * math.sin(t * 70))
    def words(im, cam):
        im = im.astype(np.float32); u = float(np.clip((t - HIT + .10) / .10, 0, 1)); sx, sy = 16 * j * math.sin(t * 83), 16 * j * math.cos(t * 71); b = 6 * math.sin(t * 2.1)
        im = stick(im, lettering("This actually", 150, (255, 255, 255, 255)), W / 2 + sx, 330 + sy + b, 1.9 - .9 * u * u, 0, u); im = stick(im, lettering("happened in", 150, (255, 255, 255, 255)), W / 2 + sx, 495 + sy + b, 1.9 - .9 * u * u, 0, u)
        v = float(np.clip((t - .42) / .12, 0, 1)); p = math.exp(-max(t - .54, 0) * 8) * math.sin(max(t - .54, 0) * 30) * .10
        return stick(im, lettering("1951", 380, (255, 226, 26, 255)), W / 2, 790 + b, (2.4 - 1.4 * v * v) * (1 + p) + .012 * t, 4 - 8 * v + 1.2 * math.sin(t * 1.9), v)
    from shots2 import foam, on_ship
    f = on_ship(t, at, -24); return scene(cam, Ocean("dawn"), [Obj(ship(t, at, -24) + foam(t, f), shadow=False)], t, focus=900, post=words)

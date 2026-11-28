import os
from comp import *
from props import *
ex = EXPR_LIST
cv = Image.new("RGBA", (8 * 250, 4 * 300), (240, 232, 246, 255))
for r, (fn, sc) in enumerate([(wanjiru_head, 0.5), (warrior_head, 0.42), (elder_head, 0.5), (mother_head, 0.42)]):
    for c, e in enumerate(ex):
        p = fn(e); draw(cv, p, T(125 + c * 250, 270 + r * 300) @ S(sc) @ T(-p.pivot[0], -p.pivot[1]))
cv.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "heads.png"))

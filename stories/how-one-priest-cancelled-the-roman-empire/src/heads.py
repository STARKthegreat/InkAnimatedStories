from comp import *
from PIL import Image
ex=["neutral","blink","anger","joy","smug","shock","fear"]
cv=Image.new("RGBA",(7*300,3*330),(243,228,195,255))
for r,(fn,sc) in enumerate([(laocoon_head,0.6),(priam_head,0.55),(odysseus_head,0.6)]):
    for c,e in enumerate(ex):
        p=fn(e); M=T(150+c*300,310+r*330)@S(sc)@T(-p.pivot[0],-p.pivot[1]); draw(cv,p,M)
cv.save('../docs/heads.png')

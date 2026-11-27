import sys; sys.path.insert(0,'.')
from comp import *
cv=canvas((243,228,195,255))
P=[("lao",(250,1700),0.95,dict(expr="neutral",armR=(-30,80,"point"),armL=(10,30,"open"))),
   ("pri",(700,1750),0.95,dict(expr="joy",armR=(-120,40,"open"),armL=(10,40,"fist"))),
   ("ody",(900,1830),0.95,dict(expr="smug",armR=(-20,120,"fist"),armL=(15,40,"open")))]
for who,root,sc,pose in P:
    for p,M in char_layers(who,root,sc,pose): draw(cv,p,M)
cv.save('../docs/lineup.png')

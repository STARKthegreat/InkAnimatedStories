"""Draw matching head cels with the 3D cast for the prop-driven action rigs."""
from functools import lru_cache
from PIL import Image, ImageDraw
from inkedkit import Act, actor, Fig, Cam, Scene
import numpy as np
from actors import regalia
from rig import Part, SC

FACES = {
    'anger': dict(knit=1, open=.33, teeth=.95, smile=-.68, crease=.6),
    'neutral': dict(lid=.28),
    'blink': dict(lid=1.22),
    'smug': dict(lid=.45,smile=.91,arch=(.1,0),smirk=.52),
    'joy': dict(smile=1,open=.47,teeth=1,lid=.43),
    'shock': dict(pop=1,open=.89,round=1,brow=.1),
    'fear': dict(pop=.64,sad=.87,open=.45,smile=-.72,sweat=.9)
}
@lru_cache(None)
def portrait(name, expression, yaw):
    a=Act(actor(name),0,0,yaw)
    a.torso().stand().hand('L',(0,-.8,.3)).hand('R',(0,-.8,.3)).done()
    pose=a.p
    extra=regalia(a,name)
    if name=='king': extra=extra[:-1]  # drop the necklace, attached to the torso
    fig=Fig(name,a,dict(FACES[expression],look=(.3,0)),extra=extra,bare=True)
    fig.prep({})
    # Keep triangle numbers stable for eye and mouth anchors.
    body=fig.ms[0]
    body.T=body.T.copy()
    body.T[~fig.actor.D['headtri']]=0
    fig.ms=[m for m in fig.ms if not hasattr(m,'spec') or (name=='greek' and m.V[:,1].mean()>7)]
    center=pose.P['head']
    cam=Cam(center+[0,0,14],center,40)
    sc=Scene(cam,1,(100,260,980,1320))
    for mesh in fig.ms: sc.add(mesh)
    cv=fig.draw(cam,0,1,sc)
    data=np.dstack([cv.c[:,:,::-1],cv.a])
    im=Image.fromarray(data)
    base=Image.new('RGBA',im.size)
    ImageDraw.Draw(base).polygon([(365,652),(515,652),(518,868),(362,868)],fill='#de7157',outline='#211017',width=7)
    base.alpha_composite(im)
    factor={'king':.64,'greek':.48,'priest':.58}[name]
    size=tuple(round(s*SC*factor) for s in base.size)
    return Part(base.resize(size,Image.Resampling.LANCZOS),(440*factor,855*factor),{})

def install(cast,n):
    # Aim along the action in profile, turn back to camera for reactions.
    for key,name in [('lao','priest'),('pri','king'),('ody','greek')]:
        def head(expr,name=name):
            yaw=46 if name=='priest' else 18
            if n in (13,17,21,25,33): yaw=18
            if n==2 and expr!='neutral': yaw=28
            return portrait(name,expr,yaw)
        cast[key]['head']=head

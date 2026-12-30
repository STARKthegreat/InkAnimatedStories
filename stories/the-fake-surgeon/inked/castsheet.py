"""One tile of the cast sheet: castsheet.py 0..11 out.png"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "inked-kit")]
from cast import *; import cv2
CALM=dict(lid=.36,smile=.35,smirk=.15,brow=.02); PANIC=dict(pop=(1.,1.),brow=.14,knit=-.9,smile=-.6,open=.75,teeth=.5,sweat=1.,pupil=.6); JOY=dict(smile=.8,teeth=.85,open=.3,wide=1.15,arch=(.3,.3)); PAIN=dict(knit=-.9,brow=.06,smile=-.8,lid=.38,squint=(.1,.3),teeth=.5,crease=.5,look=(.2,-.2)); AWE=dict(lid=.1,brow=.08,open=.25,look=(-.5,.5)); SLY=dict(lid=.45,smirk=.6,smile=.35,arch=(0,.7),look=(.6,0)); WHITE=dict(pop=(.8,.8),knit=-.7,brow=.1,smile=-.5,open=.3,sweat=1.,pupil=.7)
TILES=[("demara","CALM",10,0.),("demara_chin","PANIC",-10,.14),("demara_mask","CALM",8,0.),("demara_navy","SLY",-16,0.),("captain","JOY",14,0.),("captain_sore","PAIN",6,0.),("aide","AWE",18,0.),("tar2","JOY",-14,0.),("tar3","WHITE",10,0.),("hurt1","JOY",-10,0.),("guard1","SLY",12,0.),("cyr","CALM",180,0.)]
n=int(sys.argv[1]); l,ex,yaw,sl=TILES[n]; a=Act(actor(l),0,0,yaw); b=a.torso((.2 if n%2 else -.2),0,0,(0,0,0),(0,0,0),(2,0,4 if n%2 else -4)); a.stand()
if n==0: a.hand("R",(.16,-.32,.62),(.8,-.6,-.6),(0,.9,.45),(0,.1,1),(6,8,12,18),12,(10,6)); a.hand("L",(.30,-.86,.10),(.9,-.2,-1),(.05,-1,.15),(1,.1,.2),(14,20,26,32),3,(18,8))
elif n in(1,8): [a.hand(q,(.10,.02,.62),(1,-.8,-.3),(-.15,1,.05),(-.2,-.1,1),(4,6,10,16),15,(4,2)) for q in "LR"]
elif n==4: a.hand("R",(.22,-.20,.62),(.9,-.8,-.4),(0,1,.1),(0,-.1,1),(6,8,12,18),12,(10,6)); a.hand("L",(.26,-.90,.06),(.9,-.2,-1),(.05,-1,.15),(1,.1,.2),(14,20,26,32),3,(18,8))
else: [a.hand(q,(.26,-.90,.06),(.9,-.2,-1),(.05,-1,.15),(1,.1,.2),(14,20,26,32),3,(18,8)) for q in "LR"]
a.done(); h=a.p.P["head"]; cam=Cam((0,h[1]-.6,28),(h[0]*.5,h[1]-1.6,0),31); im=np.full((H,W,3),np.array([(.74,.88,.97),(.93,.86,.70),(.80,.90,.80),(.70,.80,.96)][(n+n//4)%4]),np.float32)
im=stage(im,cam,[Who(l,a,eval(ex),slip=sl)],{}); cv2.imwrite(sys.argv[2],(cv2.resize(im[300:1740],(540,720),interpolation=3)*255).clip(0,255).astype(np.uint8))

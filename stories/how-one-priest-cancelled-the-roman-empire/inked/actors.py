"""The principal cast and their word-timed performances."""
from inkedkit import *
from inkedkit import film
import render as old


def whiskers(r,h):
    x,y,z=(r-h).T
    return (z>-.06)&(y> -1.12)&(y<-.24-.14*abs(x)+.57*np.clip((.62-z)*2,0,1))

def sash(a):
    x,y,z=a[:,:3].T
    u=abs(y-.93*x-3.65)
    return np.where(u<.56,ID['red'],np.where(u<.70,ID['gold'],ID['cream']))

for name,cloth,hat in [('priest','cream',None),('king','red',None),('guard','blue','gold'),('greek','blue','steel'),('prince','red','gold')]:
    sage=name=='priest'
    king=name=='king'
    shape={'macrodetails/caucasian-male-young':1,'nose/nose-scale-vert-incr':.9 if sage else .25,
           'head/head-rectangular':.7 if king else .2,'mouth/mouth-scale-horiz-incr':.4,
           'chin/chin-height-incr':.65 if sage else .1}
    person(name,shape,prop=dict(head=(1.48 if king else 1.31,1.43,1.32),hand=1.24,torso=(1.24,1.2) if king else (1.,1.)),
           face=dict(y=.46,w=.415,h=.16,iris=.11),style='old' if sage else 'man',
           beard=whiskers if name in ('priest','greek','king') else None,
           colours=dict(skin='#ed8965',skin_d='#af4836',skin_l='#ffb085',palm='#f49976',
                        hair='#eee1c6' if sage else '#301921',beard='#f8edcf' if sage else '#371b1a'))
    clothes=[trousers(cloth,leg=.38),shoes('hide_d'),shirt(cloth,hem=-.7,sleeve=.51 if sage else .25,
              **(dict(paint=sash,edges=['red','gold']) if sage else {}))]
    if hat: clothes.append(cap(hat,line=.85))
    look(name,name,top=None,skirt=dict(top=1.45,length=9.6 if sage or king else 5.5,col=cloth,style="plain",stripe=True),tufts=sage,clothes=clothes)

def regalia(a,name):
    def point(phi,h,r=1.):
        return a.p.at('head',(1.01*r*math.sin(phi),h,.24+1.18*r*math.cos(phi)))
    meshes=[]
    if name in ('king','priest'):
        ring=[point(q,1.34) for q in np.linspace(0,2*math.pi,37)]
        meshes.append(tube(ring,.18 if name=='king' else .074,'gold'))
        for q in np.linspace(-2.5,2.5,13):
            if name=='king':
                meshes.append(tube([point(q,1.38),point(q,1.81,1.06),point(q,2.12,1.11)],[.26,.17,.02],'gold'))
            elif abs(q)>.1:
                d=math.copysign(.33,q)
                meshes.append(tube([point(q,1.34),point(q+d*.5,1.55,1.04),point(q+d,1.73,1.08)],[.035,.14,.01],'gold'))
    if name in ('prince','greek','guard'):
        path=[a.p.at("head",(0,2.12+.59*math.cos(q),.16+1.6*math.sin(q))) for q in np.linspace(-1.5,1.05,14)]
        meshes.append(tube(path,.38,'red' if name!='guard' else 'blue_d',flat=.62))
        meshes.append(tube([a.p.at("head",(0,1.68,0)),path[7]],.21,'gold'))
    if name=='king':
        meshes.append(tube([a.p.at("neck01",(2.05*math.sin(q),-.33-.72*math.cos(q),1.8*math.cos(q))) for q in np.linspace(-1.48,1.48,20)],.16,'gold'))
    return meshes

from plates import composite

def act(n,t,c):
    T=start(n)+t
    u=t/dur(n)
    sin=math.sin
    # Keep the original sets, distant crowds and horse. Replace the foreground cast.
    def keep(items):
        if n==4: return items[1:]
        if n==27: return items[:-1]
        if n==29: return items[:14]
        if n==14: return items[:4]
        if n==22: return items[:6]
        return items[:2 if n==26 else 1]
    def background(cam):
        return cv2.blur(composite(n,t,keep),(11,11) if n!=27 else (3,3))

    name={4:'guard',7:'king',14:'king',22:'greek',27:'prince',29:'prince'}.get(n,'priest')
    # Distance and eye line, then the roll of the camera.
    z,y={4:(25,5),7:(22,6),9:(22,5),10:(16,7),14:(16,7),22:(22,5),
         23:(15,7),26:(17,7),27:(32,1),29:(17,6),34:(13,7.6)}[n]
    z-=2.2*u
    breath=.07*sin(5*t)
    yaw=12
    pitch,turn,tilt=0,0,3*sin(4*t)
    lean=0
    e=dict(lid=.23,look=(.3,0))
    right=left=(.06,-.86,.27)
    clench=False
    items=[]
    if n in (4,7):
        guard=n==4
        lift=pop(t,1.05 if guard else 1.24,1.39 if guard else 1.53)
        yaw=32 if guard else -14
        turn=(-30 if guard else 24)*ease(u,.25,.65)
        pitch=-10*lift+4*sin(9*t)*(1-lift)
        lean=7-15*lift
        right=lerp((-.26,.72,.41) if guard else (-.36,-.23,.55+.07*sin(t*17)),(.37,.8,.28),lift)
        left=lerp(left if guard else (-.36,-.23,.55-.07*sin(t*17)),(.42,.81,.28),lift)
        e.update(smile=lift+.24,teeth=lift,open=.54*lift if guard else say(T,.92)*lift,
                 pop=.34+lift*.2,brow=.07,look=(.68-lift*.6,.25))
    elif n in (9,10):
        shout=n==10
        pulse=pop(t,.16,.44) if shout else ease(u,.22,.62)
        yaw=-18 if shout else 30
        turn=(21 if shout else -36)*pulse
        lean=9*pulse
        pitch=6*pulse+3*sin(10*t)
        clench=True
        right=lerp(right,(-.10,.38,.53) if shout else (.02,-.56,.53),pulse)
        left=(.14,-.57,.41)
        e.update(knit=.55+.45*pulse,sneer=.5,smile=-.65,teeth=.72,open=say(T,.96) if T>18.48 else .07,
                 look=(.43-.58*pulse,0),crease=.7,stretch=.05*sin(14*t))
        if shout: z-=1.6*pop(t,.75,1.0)
    elif n==14:
        nod=ease(t,.34,.76)
        pitch=-8+12*nod+12*spring(t-.45,2.2,2)
        turn=-19*nod
        e.update(pop=.9*(1-nod),round=1-nod,open=.65*(1-nod)+.15*nod,smile=nod,teeth=nod,
                 lid=.12+.38*nod,arch=(.1,0),look=(-.6,0))
    elif n==22:
        yaw=-14
        turn=35*ease(u,.35,.73)
        pitch=9+4*sin(t*7)
        right=(.01,.50+.05*sin(16*t),.12)
        grin=ease(u,.28,.6)
        e.update(sad=.8,sweat=.9,st=t,teeth=grin,smile=-.42+1.15*grin,look=(-.55+1.3*grin,.22),open=.13)
    elif n==27:
        d=t*35
        a=run(actor(name),d,x=d+3.2-4*u,yaw=-90,head=(0,35*sin(math.pi*u),0))
        a.done()
        e.update(knit=.85,open=.46,teeth=.45,pop=.6,sweat=.8,st=t)
    elif n==29:
        yaw=-24
        bite=.5-.5*math.cos(8*t)
        pitch=12*bite-6
        right=(-.34,-.23+.13*bite,.64-.18*bite)
        e.update(smile=.92,open=.64*(1-bite),teeth=.84,puff=bite,lid=.25+.62*bite,look=(-.32,-.6))
    else:
        smile=ease(t,.52,1.19) if n==34 else ease(u,.16,.62)
        yaw=16-16*smile if n==34 else -16
        turn=15*smile if n!=34 else 0
        tilt=-9*smile
        pitch=-7*smile
        e.update(smile=1.05*smile,teeth=.87*smile,lid=.32+.13*smile,look=(0,0),arch=(.11*smile,0),smirk=.45)
        if n==26:
            lean=10*smile
            right=(-.11,.26*smile,.52)
            e.update(open=say(T,.56))
        if n==34: z-=.7*smile
    blink={34:.43,22:.59,9:1.14,7:.75,14:.48}.get(n,-2)
    e['lid']+=1.14*(1-ease(abs(t-blink),.046,.113))
    if n!=27:
        a=Act(actor(name),0,0,yaw)
        a.torso(0,.25+breath,0,chest=(lean,turn*.28,0),head=(pitch,turn,tilt)).stand(.35)
        for side,target in [('L',left),('R',right)]:
            if clench: a.fist(side,target,f=(0,1,.25))
            elif side=='R' and n==26: a.hand(side,target,f=(0,1,0),curl=(3,74,78,81))
            elif side=='R' and n==29: a.fist(side,target,f=(0,1,0))
            else: a.hand(side,target,f=(0,1,.23) if target[1]>0 else (0,-1,.3),curl=12)
        a.done()
    extra=regalia(a,name)
    if n==29:
        h=a.p.P['wrist.R']
        extra.append(tube([h+[0,-.4,0],h+[0,1,0],h+[.36,1.4,0],h+[.6,1.98,0],h+[.75,2.46,0]],[.2,.21,.64,.79,.15],'clay'))
    items.append(Fig(name,a,e,extra=extra,grade=(1.16,.77,.68) if n==27 else None))
    cam=Cam((.6-u,y-.6,z),(0,y,0),42,roll=(1-2*u)*(3 if n==27 else 1.3))
    return dict(cam=cam,bg=background,items=items)

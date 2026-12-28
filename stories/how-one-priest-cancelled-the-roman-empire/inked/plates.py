"""Composite the SVG layers in a single pass per layer, using the original camera."""
import numpy as np
from numba import njit
import render as r

@njit(cache=True)
def over(dst,src,m,x0,x1,y0,y1):
    for y in range(y0,y1):
        for x in range(x0,x1):
            u=m[0,0]*x+m[0,1]*y+m[0,2]
            v=m[1,0]*x+m[1,1]*y+m[1,2]
            i,j=int(u),int(v)
            if i<0 or j<0 or i+1>=src.shape[1] or j+1>=src.shape[0]: continue
            if not (src[j,i,3] or src[j+1,i,3] or src[j,i+1,3] or src[j+1,i+1,3]): continue
            a,b=u-i,v-j
            for c in range(4):
                w=((1-a)*src[j,i,c]+a*src[j,i+1,c])*(1-b)+((1-a)*src[j+1,i,c]+a*src[j+1,i+1,c])*b
                if c==0: red=w
                elif c==1: green=w
                elif c==2: blue=w
                else:
                    alpha=w/255.
                    dst[y,x,0]=blue/255.+dst[y,x,0]*(1-alpha)
                    dst[y,x,1]=green/255.+dst[y,x,1]*(1-alpha)
                    dst[y,x,2]=red/255.+dst[y,x,2]*(1-alpha)

def draw(dst,img,M,sc):
    if not hasattr(img,'premul'):
        img.premul=np.asarray(img.convert('RGBa'))
    h,w=img.premul.shape[:2]
    box=M@np.array([[0,w/sc,0,w/sc],[0,0,h/sc,h/sc],[1]*4])
    lo=np.maximum(0,np.floor(box.min(1)).astype(int))
    hi=np.minimum([1080,1920,1],np.ceil(box.max(1)).astype(int))
    over(dst,img.premul,r.S(sc)@np.linalg.inv(M),lo[0],hi[0],lo[1],hi[1])

def composite(n,t,filter_actors=None):
    if not filter_actors and n in (1,2,8,11,13,17,18,19,20,21,24,25,33):
        from portraits import install
        install(r.CHAR,n)
    s=r.SHOTS[n-1]
    cam,actors,*options=s.fn(t+s.t0,t,s.t1-s.t0)
    if n in (1,2):
        from opening import stage
        cam,actors=stage(n,t,cam,actors)
    if filter_actors: actors=filter_actors(actors)
    layers=r.set_layers(options[0].get('set',s.set) if options else s.set)
    dst=np.zeros((1920,1080,3),np.float32)
    def layer(l,b):
        draw(dst,l.blurred(b) if b else l.img,r.cam_matrix(*cam,depth=l.depth),r.LZ)
    for l in layers[:3]:
        if l.depth<1: layer(l,s.blur)
    for back in [True,False]:
        if not back:
            for l in layers[:3]:
                if l.depth>=1: layer(l,s.blur)
        for p,m,*args in actors:
            dep=args[0] if args else 1.
            if (dep<1)!=back: continue
            img=r.blurred_part(p,s.blur) if len(args)>1 and args[1] and s.blur else p.img
            draw(dst,img,r.cam_matrix(*cam,depth=dep)@m,r.SC)
    if len(layers)==4 and s.fore: layer(layers[3],0)
    return dst

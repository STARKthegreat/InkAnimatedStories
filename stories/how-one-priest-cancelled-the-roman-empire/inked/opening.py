"""Reblock the three timed knocks around the actual rasterized plank."""
import render as r

def shift(item,x,y):
    return (item[0],r.T(x,y)@item[1],*item[2:])

def stage(n,t,cam,items):
    if n==2:
        hit=r.TW(3.41)-r.B[1]
        # Keep his eyes in the frame through the startled recoil.
        dx=62+108*r.ease((t-hit)*9)
        items[-6:]=[shift(a,dx,-60) for a in items[-6:]]
        return (cam[0]-80,*cam[1:]),items
    close=t<r.HOOK_END
    if close:
        cam=(434,1170,2.65+.08*t,0)
        dx,dy=-175,0
        impact=(418,1170)
    else:
        dx,dy=-118,-72
        items[0]=shift(items[0],0,164)
        cam=(cam[0]-54,cam[1]+45,*cam[2:])
        impact=(462,1436)
    items[1:7]=[shift(a,dx,dy) for a in items[1:7]]
    for i in range(7,len(items)):
        if len(items[i])==2:
            p,m=items[i]
            x,y,_=m@[*p.pivot,1]
            items[i]=shift(items[i],impact[0]-x,impact[1]-y)
    return cam,items

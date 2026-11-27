"""v1 mix (first voice take, whoosh on every cut). Kept for reference; mix2.py is the current mix."""
import numpy as np, subprocess, json, sys
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio'))
SR=48000
def load(fn):
    r=subprocess.run(["ffmpeg","-v","error","-i",fn,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,np.float32).copy()
vo=load("takes/vo_v1.wav"); N=len(vo)+SR//2
B=[0.0, 2.45, 4.2, 6.7, 8.45, 9.9, 11.7, 13.95, 14.97, 17.6, 20.48, 22.22, 23.35, 26.23, 27.55, 28.7, 30.3, 32.0, 33.5, 34.83,
     36.14, 37.7, 40.38, 41.38, 42.96, 44.27, 45.27, 48.44, 51.48, 54.1, 54.94, 55.68, 58.08, 60.12]
SETS=["beach","beach","walls","beach","beach","beach","beach","beach","beach","beach","beach","beach","beach","walls","walls","night","beach","beach","beach",
      "beach","beach","beach","beach","beach","hall","hall","night","sea","hall","rome","rome","rome","beach","beach"]
ev=[]
for i,b in enumerate(B[1:],1):
    loc = SETS[i]!=SETS[i-1]
    ev.append(("whoosh_low" if loc else "whoosh", b, -15 if loc else -17))
ev+= [("knock",0.61,-7),("knock_back",3.41,-5),("chime",9.95,-15),("cheer",13.1,-9),("cheer",27.7,-10),
      ("spear",21.75,-8),("groan",22.45,-5),("serpent",24.7,-9),("sting",25.7,-11),("fire",28.8,-8),
      ("bonk",31.5,-6),("chime",32.7,-13),("chop",33.64,-6),("tumble",35.2,-8),("tumble",36.6,-13),
      ("feast",43.0,-8),("sting",44.6,-13),("fire",45.6,-13),("chime",51.07,-10),("poof",54.6,-8),("poof",55.45,-6),
      ("crumble",55.78,-11),("crumble",56.52,-11),("crumble",57.26,-11),("chime",59.7,-16)]
mix=np.zeros(N,np.float32); cache={}
for name,t,db in ev:
    if name not in cache:
        x=load("sfx/%s.mp3"%name); env=np.abs(x); pk=int(np.argmax(np.convolve(env,np.ones(480)/480,'same')))
        cache[name]=(x,pk)
    x,pk=cache[name]
    if name in ("cheer","feast","fire","serpent","tumble","crumble"): pk=min(pk,int(0.15*SR))  # swells start on the beat
    st=int(t*SR)-pk
    a=max(st,0); x2=x[a-st:]; x2=x2[:N-a]
    fade=np.ones(len(x2),np.float32); L=min(len(x2),int(1.6*SR))
    if len(x2)>L: x2=x2[:L]; fade=np.ones(L,np.float32); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR))
    mix[a:a+len(x2)]+=x2*fade*10**(db/20)
# low ocean ambience under beach shots
oc=load("sfx/ocean.mp3")
for i,b in enumerate(B):
    if SETS[i]=="beach":
        e=B[i+1] if i+1<len(B) else 62.0
        a,b2=int(b*SR),int(e*SR); seg=np.resize(oc,b2-a)
        mix[a:b2]+=seg*10**(-14/20)
# duck effects under the voice a little
env=np.convolve(np.abs(np.pad(vo,(0,N-len(vo)))),np.ones(4800)/4800,'same')
duck=1-0.35*np.clip(env/0.05,0,1)
out=np.pad(vo,(0,N-len(vo)))+mix*duck
print(len(ev),"events")
out.astype(np.float32).tofile("/tmp/mix_v1.f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","/tmp/mix_v1.f32","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","pcm_s16le","final_mix_v1.wav"],check=True)

"""Shorten pauses in the ElevenLabs take, then speed up 10% (pitch kept) toward the 30 s target."""
import subprocess, re, sys, numpy as np, wave
src, dst = sys.argv[1], sys.argv[2]
KEEP, SR = 0.16, 44100
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-ac","1","-ar",str(SR),"_raw.wav"],check=True)
log = subprocess.run(["ffmpeg","-hide_banner","-i","_raw.wav","-af","silencedetect=n=-38dB:d=0.25","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
a = np.frombuffer(wave.open("_raw.wav").readframes(10**9), np.int16).astype(np.float32)
out=[]; pos=0; fade=int(0.01*SR); cuts=[]
for s,e in zip(st,en):
    if s < 0.05: continue
    cut0 = int((s + KEEP/2)*SR); cut1 = int((e - KEEP/2)*SR)
    if cut1 <= cut0: continue
    cuts.append((cut0/SR, cut1/SR))
    seg = a[pos:cut0].copy(); seg[-fade:] *= np.linspace(1,0,fade); out.append(seg)
    pos = cut1; nxt = a[pos:pos+fade]; a[pos:pos+fade] = nxt*np.linspace(0,1,len(nxt))
out.append(a[pos:])
y = np.concatenate(out).clip(-32768,32767).astype(np.int16)
w = wave.open("_tight.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
import json; json.dump({"cuts":cuts,"tempo":1.10}, open(dst+".map.json","w"))
subprocess.run(["ffmpeg","-v","error","-y","-i","_tight.wav","-af","atempo=1.10,loudnorm=I=-16:TP=-1.5:LRA=11","-ar","48000",dst],check=True)

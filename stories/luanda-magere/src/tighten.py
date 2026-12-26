"""Edit the ElevenLabs take: remove one script line, shorten pauses to KEEP s, speed up TEMPO (pitch kept).
Writes <dst>.map.json (removed intervals in raw time + tempo) so word timings can be remapped exactly."""
import subprocess, re, sys, json, numpy as np, wave
src, dst = sys.argv[1], sys.argv[2]
KEEP, SR, TEMPO = 0.2, 44100, 1.12
CUT_LINES = [(75.35, 75.92)]          # v5: "at Sondu" removed; every located source puts the stone on the Nyando River
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-ac","1","-ar",str(SR),"_raw.wav"],check=True)
log = subprocess.run(["ffmpeg","-hide_banner","-i","_raw.wav","-af","silencedetect=n=-38dB:d=0.25","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
cuts=[(s+KEEP/2, e-KEEP/2) for s,e in zip(st,en) if s>0.05 and e-s>KEEP] + CUT_LINES
cuts.sort(); merged=[]
for a,b in cuts:
    if merged and a <= merged[-1][1]: merged[-1]=(merged[-1][0], max(b, merged[-1][1]))
    else: merged.append((a,b))
a = np.frombuffer(wave.open("_raw.wav").readframes(10**9), np.int16).astype(np.float32)
out=[]; pos=0; fade=int(0.012*SR)
for c0,c1 in merged:
    i0,i1=int(c0*SR),int(c1*SR)
    seg=a[pos:i0].copy(); seg[-fade:]*=np.linspace(1,0,fade); out.append(seg)
    pos=i1; n=a[pos:pos+fade]; a[pos:pos+fade]=n*np.linspace(0,1,len(n))
out.append(a[pos:])
y=np.concatenate(out).clip(-32768,32767).astype(np.int16)
w=wave.open("_tight.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
json.dump({"cuts":merged,"tempo":TEMPO}, open(dst+".map.json","w"))
subprocess.run(["ffmpeg","-v","error","-y","-i","_tight.wav","-af","atempo=%.2f,loudnorm=I=-16:TP=-1.5:LRA=11"%TEMPO,"-ar","48000",dst],check=True)

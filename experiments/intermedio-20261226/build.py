from pathlib import Path
import sys, re, math, wave, subprocess, base64
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True,exist_ok=True)
SR=44100; eighth=60/48/3
bars=[l.split('|') for l in (ROOT/'score.txt').read_text().splitlines() if l.strip() and not l.startswith('#')]
assert len(bars)==40
pc={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def freq(p):
    a,b,c=re.fullmatch(r'([A-G])([#b]?)(\d)',p).groups()
    return 440*2**((12*(int(c)+1)+pc[a]+({'#':1,'b':-1,'':0}[b])-69)/12)
# Separate timbral registers, with natural decay overlapping following events.
# The upper instrument is slightly more metallic, not a separate melody effect.
partials=[(1,.92,.31,.17,.075), (1,.48,.22,.10,.06), (1,.38,.25,.13,.045)]
stiffness=[.00008,.00018,.00042]
pans=[-.10,-.31,.31]; amps=[.15,.17,.13]
rng=np.random.default_rng(261226)
N=round((len(bars)*6*eighth+5)*SR)
mix=np.zeros((N,2),dtype=np.float64)
events=[]
for b,row in enumerate(bars):
    assert len(row)==3
    for v,field in enumerate(row):
        pos=0
        for i,tok in enumerate(field.split()):
            p,d=tok.split(':'); d=int(d); assert d>0
            if p!='R':
                # Human-scale offsets: deterministic, never enough to invert attacks.
                t0=(b*6+pos)*eighth+([.008,0,.014][v])+rng.uniform(0,.013)
                dur=d*eighth
                f=freq(p)
                loud=amps[v]*(.92+.08*math.cos((b-4)*.34))*(1 if pos in (0,3) else .82)*rng.uniform(.91,1.05)
                if 18<=b<=28 and v==2: loud*=1.08
                if b>=34: loud*=1-.055*(b-33)
                n=round((dur+3.4)*SR); t=np.arange(n)/SR
                y=np.zeros(n)
                for k,a in enumerate(partials[v],1):
                    if k*f>=SR*.46:continue
                    f1=f*k*math.sqrt(1+stiffness[v]*k*k)
                    # Partial decay; release is damped rather than cut at score boundary.
                    tau=[2.4,1.75,1.4][v]/(1+.38*(k-1))
                    env=(1-np.exp(-t/(.010+.002*v)))*np.exp(-t/tau)*np.exp(-np.maximum(t-dur,0)/(.42+.1*(v==0)))
                    y+=a*env*np.sin(2*np.pi*f1*t+rng.uniform(0,2*np.pi))
                # Remove any discontinuity at the truncated tail.
                y[-441:]*=np.linspace(1,0,441)
                y*=loud/sum(partials[v]); idx=round(t0*SR); n=min(n,N-idx)
                for c,pan in enumerate([math.sqrt((1-pans[v])/2),math.sqrt((1+pans[v])/2)]):mix[idx:idx+n,c]+=y[:n]*pan
                events.append((b+1,v,p,pos,d))
            pos+=d
        assert pos==6,(b+1,v,pos)
# A quiet fixed stereo room, not a large synthetic wash.
dry=mix.copy()
for dt,g,swap in [(0.037,.12,True),(.061,.09,False),(.113,.06,True),(.173,.042,False),(.257,.025,True)]:
    n=round(dt*SR);mix[n:]+=g*(dry[:-n,::-1] if swap else dry[:-n])
peak=float(np.max(np.abs(mix))); mix*=.78/peak
pcm=np.rint(mix*32767).astype('<i2')
with wave.open(str(OUT/'intermedio.wav'),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(OUT/'intermedio.wav'),'-map_metadata','-1','-codec:a','libmp3lame','-b:a','192k',str(OUT/'intermedio.mp3')],check=True)
html=(ROOT/'template.html').read_text().replace('@AUDIO@',base64.b64encode((OUT/'intermedio.mp3').read_bytes()).decode())
(OUT/'preview.html').write_text(html)
print(f'{len(events)} events, {N/SR:.2f}s, sample peak {np.max(np.abs(pcm.astype(float)))/32767:.4f}, RMS {np.sqrt(np.mean(mix**2)):.4f}')

"""Deterministic modal synthesis. No sampled audio or external material."""
import math,sys,wave
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import BEAT,BARS,TAIL,events
RATE=32000
DURATION=BARS*4*BEAT+TAIL

def struck(pitch,vel,length,voice,rng):
    n=int(RATE*length); t=np.arange(n,dtype=np.float64)/RATE
    f=440*2**((pitch-69)/12)
    # Low voice is warmer; upper voices combine tuned bar modes and a short
    # inharmonic contact. Modal ratios are intentionally idealised, not a measured table.
    modes=[(1,1.0,.76),(2.01,.20,.32),(3.97,.14,.15),(6.17,.055,.09),(9.2,.018,.045)]
    if voice=='C': modes=[(1,1,.9),(2,.31,.50),(3,.16,.3),(4.12,.08,.13),(7.2,.03,.06)]
    if voice=='B': modes=[(1,1,.81),(2.03,.25,.28),(4.08,.16,.15),(6.36,.07,.07),(9.4,.025,.04)]
    y=np.zeros(n)
    for ratio,amp,decay in modes:
        if f*ratio>RATE*.46:continue
        phase=rng.uniform(-.08,.08)
        y+=amp*np.sin(2*np.pi*f*ratio*t+phase)*np.exp(-t/(decay*max(1,length*.55)))
    # Two short woody contact components: noise and a broad damped mode.
    noise=rng.normal(0,1,n)
    y+=.035*(noise-np.roll(noise,1))*np.exp(-t/.008)
    y+=.10*np.sin(2*np.pi*(1230+f*.45)*t)*np.exp(-t/.021)
    env=np.minimum(1,t/.006)*np.minimum(1,(length-t)/.055)
    return y*env*vel

def contact(vel,rng):
    t=np.arange(int(RATE*.28))/RATE
    y=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in [(113,.6,.055),(257,.4,.032),(426,.27,.026),(802,.16,.016),(1580,.08,.008)])
    y+=.10*rng.normal(size=t.size)*np.exp(-t/.006)
    return y*vel*np.minimum(1,t/.002)*np.minimum(1,(.28-t)/.02)

def add(dst,x,start,gain):
    k=int(round(start*RATE)); end=min(k+len(x),len(dst)); dst[k:end]+=x[:end-k]*gain

def render(out):
    rng=np.random.default_rng(923106); n=int(round(DURATION*RATE)); mix=np.zeros((n,2))
    for beat,voice,pitch,vel,length in events():
        start=beat*BEAT + {'A':0,'B':.014,'C':.008,'K':0}[voice]
        x=contact(vel,rng) if voice=='K' else struck(pitch,vel,length,voice,rng)
        # The near and far perspectives gradually become less distinct, then part.
        cross=max(0,1-abs(beat-48)/24)
        pan={'A':-.53+.32*cross,'B':.57-.32*cross,'C':-.06,'K':-.15}[voice]
        amp={'A':.54,'B':.45,'C':.46,'K':.62}[voice]
        for ch in range(2):
            g=math.sqrt((1+pan*(1 if ch else -1))/2)
            add(mix[:,ch],x,start,amp*g)
            # Early reflections: distinct spaces, no conventional lush reverb.
            taps=[(.025,.17),(.051,.10),(.087,.075),(.149,.045)] if voice in ('A','K') else [(.043,.23),(.079,.16),(.127,.10),(.211,.06)]
            for j,(delay,a) in enumerate(taps):
                add(mix[:,ch],x,start+delay+ch*.009,amp*a*(.83 if j%2==ch else 1.0))
    # Subtle diffuse late field, built from exact delayed copies. No infinite feedback.
    dry=mix.copy()
    for j,d in enumerate([.181,.257,.349,.463,.607,.787,1.019,1.331]):
        k=int(d*RATE); a=.043*math.exp(-d*1.5)
        mix[k:,0]+=dry[:-k,j%2]*a
        mix[k:,1]+=dry[:-k,(j+1)%2]*a
    # Retain dynamics; single peak normalisation, not compression.
    peak=np.max(np.abs(mix)); mix*=.82/peak
    pcm=np.round(np.clip(mix,-1,1)*32767).astype('<i2')
    with wave.open(str(out),'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(pcm.tobytes())
    print(f'{n/RATE:.3f}s, {len(events())} events, peak {np.max(np.abs(pcm.astype(float)))/32767:.4f}, RMS {np.sqrt(np.mean(mix**2)):.4f}')
if __name__=='__main__':render(sys.argv[1])

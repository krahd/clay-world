"""Render the original score; no external assets or network."""
import base64, json, math, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
from scipy import signal
ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT/'score.json').read_text())
SR = 44100
N = int(S['duration'] * SR)
RNG = np.random.default_rng(301226)
MIX = np.zeros((N,2), dtype=np.float64)
HARM = {'wood': [1,.15,.47,.052,.18,.026,.057,.008,.017], 'reed': [1,.41,.23,.125,.088,.04,.026,.02,.01], 'air':[1,.31,.11,.047,.016,.012]}

def smooth_noise(n, seconds):
    k=max(5, int(n/SR/seconds)+4)
    x=np.linspace(0,n-1,k)
    return np.interp(np.arange(n), x, RNG.normal(size=k))

def voice(f, duration, gain, kind, idx):
    n=round(duration*SR); t=np.arange(n)/SR
    # Individual phrase breath: slow swell, changing pressure and release.
    attack=.40+RNG.uniform(.08,.36); release=.68+RNG.uniform(.1,.42)
    env=np.sin(np.pi/2*np.clip(t/attack,0,1))**1.6
    env*=np.sin(np.pi/2*np.clip((duration-t)/release,0,1))**1.7
    breath=(.71+.29*np.sin(np.pi*np.clip(t/duration,0,1)))*np.clip(1+.068*smooth_noise(n,.53),.8,1.18)
    # No artificial vibrato synchronisation between the two carriers.
    offset=RNG.uniform(-2.1,2.1)
    cents=offset+1.05*smooth_noise(n,.38)+(1.5 if kind!='air' else 2.2)*np.sin(2*np.pi*(3.7+idx*.37)*t+RNG.uniform(0,6.28))
    phase=2*np.pi*np.cumsum(f*2**(cents/1200))/SR
    tone=np.zeros(n)
    for h,a in enumerate(HARM[kind],1):
        if h*f>SR*.42: break
        tone+=a*np.sin(h*phase+RNG.uniform(-.2,.2))*(.85+.15*breath)**(h-1)
    tone/=np.sqrt(sum(a*a for a in HARM[kind]))
    raw=RNG.normal(size=n)
    band=signal.sosfilt(signal.butter(2,[850,4700],btype='bandpass',fs=SR,output='sos'),raw)
    # Noise is strongest when pressure is rising, not constant hiss.
    breath_noise=(.038 if kind!='air' else .075)*band*(.6+.8*np.exp(-t/.6))
    return gain*env*breath*(tone+breath_noise)

for i,v in enumerate(S['voices']):
    for start,dur,note,octave,gain in v['notes']:
        y=voice(S['fundamental_hz']*S['ratios'][note]*2**octave,dur,gain,v['timbre'],i)
        a=round(start*SR); b=min(N,a+len(y)); y=y[:b-a]
        pan=(v['pan']+1)*math.pi/4
        MIX[a:b,0]+=y*math.cos(pan); MIX[a:b,1]+=y*math.sin(pan)
# A modest constructed acoustic space, not a measured room model.
# Diffuse tail with no periodic echo; early reflections carry cross-channel energy.
for ch in range(2):
    length=int(2.8*SR); t=np.arange(length)/SR
    ir=RNG.normal(size=length)*np.exp(-t/0.38)
    ir=signal.sosfilt(signal.butter(2,2900,fs=SR,output='sos'),ir)
    ir[:int(.028*SR)]=0
    ir*=.115/np.linalg.norm(ir)
    for dt,g in [(.037,.055),(.071,.04),(.117,.027)]: ir[int(dt*SR)]+=g
    wet=signal.fftconvolve(MIX[:,ch]*.7+MIX[:,1-ch]*.3,ir)[:N]
    if ch==0: tail0=wet
    else: tail1=wet
MIX[:,0]+=tail0; MIX[:,1]+=tail1
MIX*=np.minimum(1,np.arange(N)[::-1]/(SR*.35))[:,None]
MIX*=.48/np.max(np.abs(MIX))
with tempfile.TemporaryDirectory() as d:
    wav=Path(d)/'score.wav'
    with wave.open(str(wav),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
        w.writeframes(np.round(MIX*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-c:a','libmp3lame','-b:a','192k','-map_metadata','-1','-write_xing','1',str(ROOT/'audio.mp3')],check=True)
encoded=base64.b64encode((ROOT/'audio.mp3').read_bytes()).decode()
(ROOT/'index.html').write_text((ROOT/'template.html').read_text().replace('__AUDIO__',encoded),encoding='utf-8')

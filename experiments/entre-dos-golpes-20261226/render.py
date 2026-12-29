"""Render the original event score, no recorded samples. Python 3, NumPy, SciPy."""
import json, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
root = Path(__file__).resolve().parent
score = json.loads((root/'score.json').read_text())
fs = score['sample_rate']; duration = score['duration']
N = round(fs*duration); out = np.zeros((N,2), dtype=np.float64)
rng = np.random.default_rng(26122617)
def add(s, start, pan, reflections):
    p = (pan+1)*np.pi/4
    g = np.array([np.cos(p), np.sin(p)])
    i = round(start*fs); n=min(len(s),N-i)
    if n>0: out[i:i+n] += s[:n,None]*g
    # Spatially distinct early reflections, no feedback.
    for delay, gain, spread in reflections:
        j=i+round(delay*fs); n=min(len(s),N-j)
        if n>0: out[j:j+n] += s[:n,None]*gain*((1-spread)*g+spread*g[::-1])
def noise(n, lo, hi):
    return sosfilt(butter(2,[lo,hi],fs=fs,btype='bandpass',output='sos'),rng.normal(size=n))
for onset,f,v,pan in score['voices']['metal']:
    t=np.arange(round(6.8*fs))/fs
    # Bent metal plate: noninteger modes, upper partials extinguish first.
    y=np.zeros_like(t)
    for ratio,a,decay in [(1,1,1.65),(1.475,.31,1.22),(2.08,.26,.81),(2.96,.18,.48),(4.19,.12,.29),(5.42,.07,.15),(7.09,.05,.09)]:
        ph=2*np.pi*f*ratio*t + .12*(1-np.exp(-t/.025))
        y+=a*np.sin(ph)*np.exp(-t/decay)
    y*=1-np.exp(-t/.0017)
    y+=.13*noise(len(t),1100,6800)*np.exp(-t/.019)
    y*=np.minimum(1,(6.8-t)/.12)
    add(.28*v*y,onset,pan,[(.041,.15,.65),(.089,.10,.8),(.153,.057,.7),(.233,.03,.9)])
for onset,f,v,pan in score['voices']['wood']:
    t=np.arange(round(.65*fs))/fs
    y=np.zeros_like(t)
    for ratio,a,decay in [(1,1,.075),(1.33,.43,.042),(2.17,.34,.024),(3.81,.21,.013),(5.27,.13,.007)]:
        y+=a*np.sin(2*np.pi*f*ratio*t)*np.exp(-t/decay)
    y*=1-np.exp(-t/.0007)
    y+=.8*noise(len(t),800,7800)*np.exp(-t/.006)
    add(.24*v*y,onset,pan,[(.019,.095,.25),(.053,.037,.7)])
for onset,d,v,pan,f0,f1 in score['voices']['friction']:
    t=np.arange(round(d*fs))/fs; u=t/d
    # Scraping is a cluster of independently damped resonances under a slow gesture.
    env=np.sin(np.pi*u)**1.5
    raw=noise(len(t),230,5000)
    # Sliding resonances are made by amplitude crossfading three fixed bands.
    bands=[]
    for f in np.linspace(f0,f1,3):
        bands.append(sosfilt(butter(2,[f*.8,f*1.24],fs=fs,btype='bandpass',output='sos'),raw))
    z=np.zeros_like(t)
    for k,b in enumerate(bands): z+=b*np.maximum(0,1-np.abs(u*2-k))
    grit=.55+.20*np.sin(2*np.pi*(8*t+1.3*t*t))+.16*np.sin(2*np.pi*21.3*t)
    add(.32*v*env*grit*(z+.12*raw),onset,pan,[(.036,.11,.5),(.102,.07,.7)])
# Natural tails retained; fade only the final half second. Fixed gain, no limiting.
out[-fs//2:] *= np.linspace(1,0,fs//2)[:,None]
peak=np.max(np.abs(out)); gain=.78/peak; out*=gain
pcm=np.rint(np.clip(out,-1,1)*32767).astype('<i2')
p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(p),'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(fs);w.writeframes(pcm.tobytes())
print(json.dumps({'duration':duration,'events':{k:len(v) for k,v in score['voices'].items()},'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2))),'render_gain':float(gain)}))

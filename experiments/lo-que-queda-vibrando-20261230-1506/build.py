from pathlib import Path
import json, base64, subprocess, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
P=Path(__file__).resolve().parent
s=json.loads((P/'score.json').read_text()); fs=s['sample_rate']; n=round(fs*s['duration'])
rng=np.random.default_rng(1452026)
x=np.zeros(n); dry=np.zeros((n,2))
def hz(m,c=0): return 440*2**((m-69+c/100)/12)
for i,(at,m,amp,bright) in enumerate(s['events']):
    f=hz(m); t=np.arange(int(fs*3.6))/fs
    y=np.zeros(len(t)); pick=0.19+0.05*np.sin(i*1.1)
    for k in range(1,min(22,int(17000/f))+1):
        freq=f*k*np.sqrt(1+0.000045*k*k)
        weight=np.sin(np.pi*k*pick)/(k**(1.05+0.85*(1-bright)))
        tau=(0.46+0.45*(1-bright))/(1+0.17*k**1.32)
        y+=weight*np.sin(2*np.pi*freq*t+0.13*np.sin(k*1.4))*np.exp(-t/tau)
    noise=sosfilt(butter(2,[720,5400],btype='bandpass',fs=fs,output='sos'),rng.normal(size=len(t)))
    y+=0.055*bright*noise*np.exp(-t/0.016)
    y*=amp*(1-np.exp(-t/0.003)); y[-256:]*=np.linspace(1,0,256)
    start=round(at*fs); y=y[:n-start]; x[start:start+len(y)]+=y
    dry[start:start+len(y),0]+=y*0.86; dry[start:start+len(y),1]+=y*0.52
wet=np.zeros_like(dry)
for m,c,decay,pan,gain in s['modes']:
    r=np.exp(-1/(decay*fs)); pole=r*np.exp(2j*np.pi*hz(m,c)/fs)
    z=2*lfilter([1-r],[1,-pole],x).real*gain
    wet[:,0]+=z*np.sqrt((1-pan)/2); wet[:,1]+=z*np.sqrt((1+pan)/2)
y=dry*0.61+wet*3.5
y[-int(fs*1.2):]*=np.linspace(1,0,int(fs*1.2))[:,None]
y*=0.84/np.max(np.abs(y))
with wave.open(str(P/'render.wav'),'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(fs); w.writeframes(np.round(y*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(P/'render.wav'),'-map_metadata','-1','-codec:a','libmp3lame','-b:a','192k',str(P/'audio.mp3')],check=True)
(P/'render.wav').unlink()
a=base64.b64encode((P/'audio.mp3').read_bytes()).decode()
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lo que queda vibrando</title><style>*{box-sizing:border-box}body{margin:0;background:#e8e5df;color:#262521;font:16px Georgia,serif;min-height:100svh;display:grid;place-items:center}main{width:min(100%,38rem);padding:2.5rem 1.5rem}h1{font-size:clamp(2rem,6vw,3rem);font-weight:400;line-height:1.05;margin:0 0 2.8rem}p{font-size:.9rem;color:#5e5a53;line-height:1.5}audio{width:100%;display:block}footer{margin-top:2rem;font-size:.8rem;color:#5e5a53}</style></head><body><main><h1>Lo que queda vibrando</h1><audio controls preload="metadata" aria-label="Lo que queda vibrando" src="data:audio/mpeg;base64,DATA"></audio><p>Para una cuerda y un cuerpo resonante.</p><footer>Clay World &middot; 30.12.2026</footer></main></body></html>'''.replace('DATA',a)
(P/'index.html').write_text(html,encoding='utf-8')
for l,h in [(1,18),(24,46),(51,64),(66,86),(86,90)]:
    sl=slice(l*fs,h*fs);print(l,h,'dry rms',float(np.sqrt(np.mean((dry[sl]*.61)**2))),'wet rms',float(np.sqrt(np.mean((wet[sl]*3.5)**2))))

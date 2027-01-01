"""Render the score using deterministic original synthesis. Python 3, numpy,
scipy, ffmpeg with libmp3lame. Outputs MP3 and self-contained HTML."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
import subprocess, tempfile, base64
from score import events,BPM
R=44100; beat=60/BPM/2; length=48*7*beat+5
rng=np.random.default_rng(291406)
y=np.zeros((round(length*R),2),dtype=np.float64)
def envelope(t,a,d):
    return np.minimum(t/a,1)*np.exp(-t/d)
def place(x,start,pan,amp):
    k=round(start*R); n=min(len(x),len(y)-k)
    if n<=0:return
    y[k:k+n]+=x[:n,None]*amp*np.array([np.cos(pan*np.pi/2),np.sin(pan*np.pi/2)])
for voice,pos,pitch,duration,amp in events():
    f=440*2**((pitch-69)/12); dur=duration*beat; start=.6+pos*beat
    if voice=='wood':
        t=np.arange(round((dur+.55)*R))/R
        # Plucked strings: high partials die quickly; slightly unequal resonances.
        x=np.zeros(len(t))
        for k,w in enumerate([1,.65,.34,.22,.14,.08,.04],1):
            x+=w*np.sin(2*np.pi*f*k*(1+0.00009*k*k)*t+.15*k)*envelope(t,.004,.72/(k**.67))
        x*=np.exp(-np.maximum(0,t-dur)/.11)
        x+=.08*rng.normal(size=len(t))*envelope(t,.001,.012)
        place(x*.28,start+rng.uniform(-.009,.009),.25,amp)
    elif voice=='metal':
        t=np.arange(round((dur+1.65)*R))/R
        x=sum(w*np.sin(2*np.pi*f*k*t+.35*k)*envelope(t,.008,decay) for k,w,decay in [(1,1,1.2),(2.001,.35,.85),(2.76,.17,.22),(4.03,.09,.17),(5.41,.04,.10)])
        x*=np.exp(-np.maximum(0,t-dur)/.65)
        place(x*.25,start+rng.uniform(-.014,.014),.77,amp)
    elif voice=='reed':
        t=np.arange(round((dur+.7)*R))/R
        mod=.0017*np.sin(2*np.pi*4.1*t)+.0013*np.sin(2*np.pi*.73*t)
        phase=2*np.pi*f*np.cumsum(1+mod)/R
        x=np.sin(phase)+.42*np.sin(2*phase+.4)+.16*np.sin(3*phase)+.07*np.sin(4*phase+.6)
        e=np.minimum(t/.19,1)*np.exp(-np.maximum(0,t-dur)/.22)*(.87+.13*np.sin(2*np.pi*.54*t+.7))
        place(x*e*.22,start,.48,amp)
    else:
        t=np.arange(round(.25*R))/R
        n=signal.sosfilt(signal.butter(2,[380,3500],btype='bandpass',fs=R,output='sos'),rng.normal(size=len(t)))
        x=(n*.5+np.sin(2*np.pi*(pitch*4.2)*t))*envelope(t,.001,.026)
        place(x*.18,start,.43,amp)
# A fixed small-room stereo response. The sparse tail is not a new instrument.
for channel in range(2):
    ir=np.zeros(round(1.5*R)); ir[0]=1
    for delay,gain in [(0.029,.10),(.047,.08),(.079,.07),(.121,.045),(.193,.035)]:
        ir[round((delay+channel*.006)*R)]=gain
    tt=np.arange(len(ir))/R
    diffuse=signal.sosfilt(signal.butter(1,2900,fs=R,output='sos'),rng.normal(size=len(ir)))
    ir+=diffuse*np.exp(-tt/0.27)*.00095
    ir[0]=1
    y[:,channel]=signal.fftconvolve(y[:,channel],ir)[:len(y)]
y=signal.sosfilt(signal.butter(2,32,btype='highpass',fs=R,output='sos'),y,axis=0)
y*=.86/max(abs(y).max(),1e-9)
y[-R:]*=np.linspace(1,0,R)[:,None]
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/'render.wav'; wavfile.write(p,R,np.int16(np.clip(y,-1,1)*32767))
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(p),'-map_metadata','-1','-c:a','libmp3lame','-b:a','160k',str(root/'audio.mp3')],check=True)
data=base64.b64encode((root/'audio.mp3').read_bytes()).decode()
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Patio de invierno</title><style>html{color-scheme:dark;background:#171c20;color:#e4dcd0}body{margin:0;min-height:100svh;display:grid;place-items:center;font:16px Georgia,serif}main{width:min(84vw,32rem);padding:3rem 0}h1{font-size:clamp(1.6rem,5vw,2.6rem);font-weight:400;letter-spacing:-.02em;margin:0 0 2rem}audio{width:100%;display:block}p{margin:1.2rem 0 0;font:12px system-ui,sans-serif;color:#bcb6ab;letter-spacing:.08em}a{color:inherit}</style><main><h1>Patio de invierno</h1><audio controls preload="metadata" aria-label="Patio de invierno"><source type="audio/mpeg" src="data:audio/mpeg;base64,'''+data+'''">Su navegador no permite reproducir este audio.</audio><p>COMPOSICIÓN PARA CUATRO VOCES · 2′ 05″</p></main></html>'''
(root/'index.html').write_text(html,encoding='utf-8')
print(f'{len(y)} frames, {len(y)/R:.3f}s, peak={abs(y).max():.4f}, RMS={np.sqrt(np.mean(y*y)):.4f}')

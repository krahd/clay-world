"""Tres maneras de caer. Original deterministic synthesis, Python/NumPy/SciPy/FFmpeg."""
from pathlib import Path
import numpy as np
import json, wave, subprocess, base64
from scipy.signal import fftconvolve
ROOT=Path(__file__).resolve().parent
SR=44100; P=.31; BAR=12*P; DUR=94.0
# Each bar is a deliberately voiced pitch field. MIDI pitch; offsets in semitones.
# A low body, two upper voices. The upper figures change their phase against the body.
fields=[(45,64,72),(45,64,71),(43,62,71),(43,62,69),
        (41,60,69),(41,60,67),(45,64,71),(45,64,72),
        (48,67,74),(48,67,76),(47,66,74),(47,66,72),
        (43,62,71),(43,62,74),(41,64,72),(41,65,69),
        (45,64,72),(45,64,71),(43,62,71),(43,62,69),
        (41,60,69),(41,60,67),(45,64,71),(45,64,72)]
events=[]
def add(bar, pulse, voice, pitch, strength, length):
    events.append(dict(t=round(bar*BAR+pulse*P+0.65,6),voice=voice,midi=pitch,amp=strength,length=length))
for b,(lo,mid,hi) in enumerate(fields):
    if b<8:
        low=[(0,0,.78),(7,7,.36)] if b not in (3,7) else [(0,0,.64)]
        middle=[(2,0,.57),(5,3 if b in (1,5) else 2,.39),(9,0,.46)]
        upper=[(3,0,.38),(8,-2,.46),(11,0,.24)] if b>0 else [(8,0,.35)]
    elif b<16:
        low=[(0,0,.67),(5,7,.39),(10,0,.45)] if b not in (11,15) else [(0,0,.55),(9,-5,.40)]
        middle=[(1,0,.57),(4,2,.46),(7,0,.54),(10,-3,.43)]
        upper=[(2,0,.53),(5,-2,.40),(8,0,.54),(11,2,.32)]
        if b in (11,15): middle=middle[:2]; upper=upper[:2]
    else:
        low=[(0,0,.65),(7,7,.27)] if b<22 else [(0,0,.58)]
        middle=[(3,0,.54),(6,2,.32),(10,0,.33)] if b<21 else [(3,0,.45),(10,0,.29)]
        upper=[(1,0,.42),(6,-2,.32),(10,0,.26)] if b<21 else [(6,0,.36)]
        if b==23: middle=[(3,0,.37)]; upper=[(6,0,.26)]
    for voice,base,part in [(0,lo,low),(1,mid,middle),(2,hi,upper)]:
        for p,off,a in part: add(b,p,voice,base+off,a,[3.5,2.65,2.25][voice])
events.sort(key=lambda e:e['t'])
(ROOT/'score.json').write_text(json.dumps(dict(title='Tres maneras de caer',sample_rate=SR,pulse_seconds=P,duration=DUR,events=events),indent=2)+'\n')
audio=np.zeros((int(SR*DUR),2),dtype=np.float64)
# Each resonance has a coherent fundamental and a small, faster-decaying inharmonic spectrum.
# Fixed mild pitch offsets give independent colour, not random tuning per strike.
partials=[[(1,1,1.15),(2.003,.26,.44),(3.01,.14,.23),(4.18,.20,.13),(6.32,.08,.08)],
[(1,1,.66),(2.01,.45,.36),(2.76,.23,.30),(4.08,.16,.14),(5.52,.10,.08)],
[(1,1,.56),(1.997,.33,.35),(3.005,.26,.21),(4.71,.18,.12),(7.16,.085,.07)]]
for i,e in enumerate(events):
    v=e['voice']; f=440*2**((e['midi']-69+[0,-.035,.023][v])/12)
    t=np.arange(int(e['length']*SR))/SR
    attack=1-np.exp(-t/[.009,.005,.0035][v]); sig=np.zeros_like(t)
    for j,(r,a,decay) in enumerate(partials[v]):
        if f*r<SR*.43: sig+=a*np.exp(-t/decay)*np.sin(2*np.pi*f*r*t+(.13*j+.17*i))
    sig*=attack*np.minimum(1,(e['length']-t)/.08)*e['amp']*[.85,.59,.46][v]
    pan=[0,-.53,.53][v]; gain=np.sqrt([(1-pan)/2,(1+pan)/2]); k=round(e['t']*SR)
    audio[k:k+len(t)]+=sig[:,None]*gain
# Short asymmetrical early reflections and a quiet diffuse tail; deterministic.
rng=np.random.default_rng(81); irt=np.arange(int(SR*1.6))/SR
for c in range(2):
    ir=rng.normal(0,1,len(irt))*np.exp(-irt*5.5); ir[:int(SR*.031)]=0
    ir*=.115/np.sqrt(np.sum(ir**2)); wet=fftconvolve(audio[:,c],ir)[:len(audio)]
    audio[:,c]+=wet
    for d,g in [(0.047+c*.011,.10),(.079+c*.013,.055)]:
        k=int(d*SR); audio[k:,c]+=audio[:-k,1-c].copy()*g
# Preserve dynamics; no compression.
audio*=.86/np.max(np.abs(audio)); audio[-SR:]*=np.linspace(1,0,SR)[:,None]
with wave.open(str(ROOT/'render.wav'),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.rint(audio*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(ROOT/'render.wav'),'-c:a','libmp3lame','-b:a','192k','-map_metadata','-1',str(ROOT/'audio.mp3')],check=True)
(ROOT/'render.wav').unlink()
b64=base64.b64encode((ROOT/'audio.mp3').read_bytes()).decode()
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tres maneras de caer</title><style>html{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#161716;color:#e2dfd2;min-height:100svh;display:grid;place-items:center;font-family:Georgia,serif}main{width:min(88vw,520px);padding:28px 0}h1{font-weight:400;font-size:clamp(30px,6vw,52px);line-height:1.05;margin:0 0 2.7rem}audio{width:100%;height:54px}p{font:12px system-ui;letter-spacing:.12em;color:#aaa99e;margin-top:24px}</style><main><h1>Tres maneras<br>de caer</h1><audio controls preload="metadata" src="data:audio/mpeg;base64,''' + b64 + '''"></audio><p>1′ 34″ · ESTÉREO</p></main></html>'''
(ROOT/'index.html').write_text(html)
print('events',len(events),'peak',float(np.max(np.abs(audio))),'RMS',float(np.sqrt(np.mean(audio**2))))

#!/usr/bin/env python3
"""Original electroacoustic composition. Python 3, numpy, scipy, ffmpeg."""
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
import subprocess, tempfile, base64, wave, json

ROOT=Path(__file__).resolve().parent
SR=44100
DURATION=112
rng=np.random.default_rng(38128)
score=[]
def hit(t, kind, pitch, amp, pan):
    score.append((round(t,5),kind,pitch,amp,pan))
# Seven eighths; the ostinato is interrupted rather than looped throughout.
u=.37
bar=7*u
# Opening: exposed dry wood and resonant lower register, with breaths.
opening=[(0,0,0),(1,3,1),(2,7,0),(3,5,2),(4,2,1),(5,3,0),(6,0,2),(7,7,1)]
for b, p, variant in opening:
    t=1.3+b*bar
    if b in (0,2,4,6): hit(t,'bronze',38+(0 if b<4 else 3),.55,-.15)
    for j,off in enumerate(([0,3,5],[0,2,5],[1,3,6])[variant]):
        if (b,j) in [(0,2),(3,1),(6,0)]: continue
        hit(t+off*u,'wood',62+p+(0 if j!=1 else -12),[.52,.32,.42][j],-.53)
    if b in (1,3,4,7): hit(t+(4 if b!=7 else 6)*u,'glass',74+p,.32,.58)
# Second episode: a separate, slow five-pulse melody crossing the seven.
start=22.8
low=[38,38,41,36,43,38,39,36,41,38,36]
for b,p in enumerate(low):
    t=start+b*bar
    hit(t,'bronze',p,.42+.09*(b%3==0),-.20)
    offs=([0,3,5],[0,2,5],[0,3,6],[1,3,5])[b%4]
    notes=[62,65,69,67,64,65,62,60,63,67,65]
    for j,o in enumerate(offs):
        hit(t+o*u,'wood',notes[b]+(0, -5, 2)[j],(.45,.34,.36)[j],-.60+.12*(j==1))
    if b in (3,7,10): hit(t+6.5*u,'wood',50,.26,-.4)
mel=[81,77,79,74,76,72,77,75,74,81,79,76,72,74,75,69]
for i,p in enumerate(mel):
    t=start+.92+i*5*u + (0.09 if i%4==2 else 0)
    if t<51.5 and i not in (4,12): hit(t,'glass',p,.38 if i%3 else .49,.55)
# Central section: metallic hockets. A set of composed six-note cells, with
# uneven rests and phrase boundaries, not random notes or repeated chords.
start=52.0
cells=[(62,69,65,74,67,76),(63,70,67,77,69,75),(60,67,64,72,65,74),
       (65,72,69,77,70,79),(62,69,65,74,67,76),(59,66,62,71,64,74),
       (60,67,63,72,65,75),(62,69,65,74,67,76),(57,64,60,69,62,72)]
for b,c in enumerate(cells):
    t=start+b*bar
    hit(t+.04,'bronze',[38,39,36,41,38,35,36,38,33][b],.56 if b in (0,3,6) else .39,-.1)
    for j,(o,p) in enumerate(zip([0,1,2.5,3.5,5,6],c)):
        if (b,j) in [(0,3),(3,1),(5,4),(7,2),(8,3),(8,4),(8,5)]: continue
        kind='steel' if j%2 else 'wood'
        hit(t+o*u,kind,p,[.53,.45,.34,.4,.47,.32][j]*(1.0 if b<7 else .81),-.63 if j%2==0 else .52)
    if b in (1,2,4,5,6): hit(t+1.75*u,'glass',c[-1]+5,.24,.22)
# After the abrupt cessation: echoes become a second, spacious phrase.
for t,k,p,a,pan in [
 (77.8,'glass',76,.29,.50),(78.7,'bronze',38,.42,-.19),(81.2,'wood',62,.34,-.6),
 (82.65,'wood',65,.29,-.56),(83.25,'glass',74,.27,.56),(86.1,'bronze',36,.41,-.15),
 (87.2,'steel',67,.27,.48),(89.0,'wood',62,.31,-.6),(90.35,'glass',72,.34,.45),
 (92.75,'bronze',41,.33,-.2),(94.2,'wood',65,.29,-.55),(95.0,'wood',67,.21,-.56),
 (96.3,'steel',69,.31,.42),(99.0,'glass',74,.28,.50),(100.85,'bronze',38,.40,-.14),
 (102.1,'wood',62,.22,-.56),(103.45,'glass',69,.24,.47),(105.4,'bronze',38,.24,-.05),
 (105.8,'glass',74,.19,.36)]: hit(t,k,p,a,pan)
score.sort()

def modal(kind,pitch):
    f=440*2**((pitch-69)/12)
    # Modal frequencies and time constants, not samples of real instruments.
    params={
      'wood':([1,2.756,5.404,8.93],[1,.35,.14,.065],[.32,.105,.052,.026],.48,.09),
      'bronze':([1,1.49,2.003,2.75,3.99,5.28],[1,.20,.29,.16,.11,.055],[2.6,1.9,1.38,.9,.48,.25],6.7,.045),
      'glass':([1,2.01,2.74,4.04,5.43],[1,.27,.18,.12,.07],[1.62,1.1,.63,.39,.22],4.5,.035),
      'steel':([1,1.006,2.40,3.06,4.31,6.04],[1,.40,.24,.15,.10,.055],[.88,.72,.44,.26,.16,.08],2.7,.065)}
    ratios,weights,taus,length,noise=params[kind]
    t=np.arange(round(length*SR))/SR
    sig=np.zeros_like(t)
    for ratio,w,tau in zip(ratios,weights,taus):
        freq=f*ratio*(1+rng.uniform(-.0007,.0007))
        if freq<SR*.46:
            sig+=w*np.sin(2*np.pi*freq*t)*np.exp(-t/tau)
    # A rounded, brief noisy contact; no hard sample discontinuity.
    sig+=noise*rng.normal(size=t.size)*np.exp(-t/.006)
    sig*=np.minimum(1,t/.0015)
    sig*=np.minimum(1,(length-t)/.045)
    return sig / (np.max(np.abs(sig))+1e-9)

def render():
    dry=np.zeros((SR*DURATION,2),np.float64)
    for t,k,p,a,pan in score:
        sig=modal(k,p)*a
        i=int(round(t*SR)); n=min(len(sig),len(dry)-i)
        dry[i:i+n,0]+=sig[:n]*np.sqrt((1-pan)/2)
        dry[i:i+n,1]+=sig[:n]*np.sqrt((1+pan)/2)
    # Small diffuse room, with early reflections and decaying stereo tail.
    wet=np.zeros_like(dry)
    for c in range(2):
        ir=np.zeros(int(1.8*SR))
        for delay,gain in [(0.024,.30),(.049,.18),(.083,.11),(.132,.085)]:
            ir[round((delay+c*.006)*SR)]=gain
        inds=rng.integers(round(.05*SR),len(ir),1800)
        np.add.at(ir,inds,rng.normal(0,.025,len(inds))*np.exp(-inds/(.31*SR)))
        wet[:,c]=fftconvolve(dry[:,c]*.78+dry[:,1-c]*.22,ir,mode='full')[:len(dry)]
    mix=dry+.29*wet
    mix[-SR:]*=np.linspace(1,0,SR)[:,None]
    mix*=.87/np.max(np.abs(mix))
    return mix

def build():
    mix=render()
    with tempfile.TemporaryDirectory() as d:
        wav=Path(d)/'score.wav'
        with wave.open(str(wav),'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-codec:a','libmp3lame','-b:a','160k','-map_metadata','-1',str(ROOT/'audio.mp3')],check=True)
    audio=base64.b64encode((ROOT/'audio.mp3').read_bytes()).decode('ascii')
    html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El fondo del metal</title><style>
    :root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#eae7de;color:#343633;font:16px Georgia,serif;min-height:100svh;display:grid;place-items:center}main{width:min(92vw,36rem);padding:3rem 1.1rem 4rem}h1{font-size:clamp(2rem,7vw,3.1rem);font-weight:400;letter-spacing:-.045em;margin:0 0 3.3rem}audio{width:100%;display:block}p{font:12px system-ui,sans-serif;letter-spacing:.08em;color:#555951;margin-top:1.5rem}</style></head><body><main><h1>El fondo del metal</h1><audio controls preload="metadata" aria-label="El fondo del metal"><source type="audio/mpeg" src="data:audio/mpeg;base64,AUDIO"></audio><p>1:52 · ESTÉREO</p></main></body></html>'''
    (ROOT/'index.html').write_text(html.replace('AUDIO',audio),encoding='utf-8')
    print(json.dumps({'events':len(score),'frames':len(mix),'peak':float(np.max(np.abs(mix))),'rms':float(np.sqrt(np.mean(mix**2)))},indent=2))
if __name__=='__main__': build()

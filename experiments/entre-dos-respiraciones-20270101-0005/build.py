from pathlib import Path
import base64, subprocess, wave
import numpy as np
from score import LOW,HIGH
P=Path(__file__).resolve().parent
SR=32000; BEAT=.75; LENGTH=88
mix=np.zeros((int(SR*LENGTH),2),dtype=np.float64)
rng=np.random.default_rng(17391)
for voice,score in enumerate((LOW,HIGH)):
    for bar,events in enumerate(score):
        for offset,note,dur,vel in events:
            start=(4*bar+offset)*BEAT + rng.uniform(-.012,.012)
            start=max(0,start); hold=dur*BEAT; f=440*2**((note-69)/12)
            tail=2.0 if voice==0 else 2.8
            t=np.arange(int(SR*(hold+tail)))/SR
            x=np.zeros(len(t)); phase=rng.uniform(0,2*np.pi,6)
            if voice==0:
                ratios=[1,2.001,3.007,4.019,5.032,7.11]
                amps=[1,.39,.22,.11,.065,.028]
                for j,(r,a) in enumerate(zip(ratios,amps)):
                    x+=a*np.sin(2*np.pi*f*r*t+phase[j])*np.exp(-t*(.64+j*.86))
                env=(1-np.exp(-t/.013))*np.exp(-np.maximum(t-hold,0)/.23)
                pan=-.29
            else:
                ratios=[1,2,3.003,4.01,5.018,6.04]
                amps=[1,.21,.105,.07,.032,.02]
                wobble=.005*np.sin(2*np.pi*.71*t+phase[1])
                for j,(r,a) in enumerate(zip(ratios,amps)):
                    x+=a*np.sin(2*np.pi*f*r*t+phase[j]+wobble*(j+1))*np.exp(-t*(.13+j*.48))
                env=(1-np.exp(-t/.075))*np.exp(-np.maximum(t-hold,0)/.65)
                pan=.29
            x*=env*vel*(.22 if voice==0 else .19)
            at=int(start*SR); end=min(at+len(x),len(mix)); x=x[:end-at]
            mix[at:end,0]+=x*np.sqrt((1-pan)/2);mix[at:end,1]+=x*np.sqrt((1+pan)/2)
# Short, deterministic cross-channel room reflections; no sampled impulse response.
dry=mix.copy()
for seconds,gain in [(.031,.10),(.057,.08),(.093,.055),(.151,.045),(.227,.031),(.331,.022),(.487,.013)]:
    d=int(seconds*SR); mix[d:]+=dry[:-d,::-1]*gain
mix[-SR:]*=np.linspace(1,0,SR)[:,None]
peak=float(np.max(np.abs(mix))); mix*=.56/max(peak,1e-12)
with wave.open(str(P/'mix.wav'),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(P/'mix.wav'),'-codec:a','libmp3lame','-b:a','96k','-map_metadata','-1',str(P/'mix.mp3')],check=True)
audio=base64.b64encode((P/'mix.mp3').read_bytes()).decode()
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Entre dos respiraciones</title><style>html{color-scheme:light;background:#f4f1e9;color:#302d29}body{margin:0;min-height:100svh;display:grid;place-items:center;font-family:Georgia,serif}main{width:min(86vw,480px);padding:4rem 0}h1{font-size:clamp(26px,6vw,38px);font-weight:normal;line-height:1.12;margin:0 0 1.1rem}p{font-size:15px;color:#5f5951;margin:0 0 2.5rem}audio{width:100%;display:block}footer{margin-top:3rem;color:#777;font:12px system-ui}a{color:inherit}</style><main><h1>Entre dos respiraciones</h1><p>Composición para dos voces instrumentales · 1:28</p><audio controls preload="metadata" aria-label="Entre dos respiraciones"><source type="audio/mpeg" src="data:audio/mpeg;base64,AUDIO"></audio><footer>1 de enero de 2027</footer></main></html>'''
(P/'preview.html').write_text(html.replace('AUDIO',audio),encoding='utf-8')
print('duration',LENGTH,'peak',float(np.max(np.abs(mix))),'rms',float(np.sqrt(np.mean(mix**2))))
(P/'mix.wav').unlink()

from pathlib import Path
import numpy as np, csv, subprocess, base64, wave
R=Path(__file__).resolve().parent; P=R/'public-port'; P.mkdir(exist_ok=True)
SR=44100; BPM=84; beat=60/BPM
# Each phrase is 5 quarter beats. Pitch is MIDI, duration in beats, voice A/B/C; '-' is a rest.
# Section I: the phrase travels as separated fragments; Section II closes the seams.
phrases=[
('I', '62:1.5:A 65:0.5:B 64:1:C 57:1:A -:1:-'),
('I', '60:1:B 62:0.5:C 69:1.5:A 67:1:B -:1:-'),
('I', '65:1:C 64:0.5:A 62:1:B 60:0.5:C 57:1.5:A -:0.5:-'),
('I', '55:1:B 60:1:C 62:2:A 64:0.5:B -:0.5:-'),
('I', '65:1.5:C 67:0.5:A 64:1:B 62:1:C 60:1:A'),
('I', '57:0.5:B 62:0.5:C 65:2:A 63:0.5:B 62:1:C -:0.5:-'),
('I', '60:1:A 58:1:B 57:1:C 55:0.5:A 57:1:B -:0.5:-'),
('I', '62:3:C 64:0.5:B 65:0.5:A -:1:-'),
('II', '69:0.5:A 67:0.5:B 65:0.5:C 64:0.5:A 62:1:B 64:0.5:C 65:0.5:A 67:1:B'),
('II', '72:0.5:C 69:0.5:A 67:0.5:B 65:0.5:C 64:0.5:A 62:0.5:B 60:0.5:C 62:0.5:A 65:1:B'),
('II', '70:0.5:C 69:0.5:A 67:0.5:B 65:1:C 64:0.5:A 65:0.5:B 67:0.5:C 69:1:A'),
('II', '68:0.5:B 69:0.5:C 72:1:A 70:0.5:B 67:0.5:C 65:0.5:A 64:0.5:B 62:1:C'),
('II', '60:0.5:A 62:0.5:B 64:0.5:C 65:0.5:A 69:1:B 67:0.5:C 65:0.5:A 63:0.5:B 62:0.5:C'),
('II', '61:0.5:A 62:0.5:B 65:0.5:C 69:0.5:A 67:0.5:B 64:0.5:C 62:1:A 57:0.5:B 60:0.5:C'),
('II', '62:0.5:A 65:0.5:B 69:0.5:C 74:1.5:A 72:0.5:B 69:0.5:C 67:1:A'),
('II', '65:0.5:B 64:0.5:C 62:1:A 60:0.5:B 57:0.5:C 55:0.5:A 57:0.5:B 62:1:C'),
]
# Final section: the same contour opens into independently held voices.
# Each row gives absolute offset within the bar, pitch and length; durations may cross barlines.
chorale=[
{'A':[(0,62,3),(3.5,64,1.5)],'B':[(0.75,57,4.25)],'C':[(2,65,2.6)]},
{'A':[(0,65,2),(2.5,67,2.5)],'B':[(0,60,3.5),(4,58,1)],'C':[(0.5,69,4)]},
{'A':[(0,64,4)],'B':[(0,55,5)],'C':[(1,67,2),(3.5,69,1.5)]},
{'A':[(0,62,2.5),(3,60,2)],'B':[(0,57,4.5)],'C':[(0,65,3.8)]},
{'A':[(0,58,2),(2.5,57,2.5)],'B':[(0.5,53,4.5)],'C':[(0,65,4.8)]},
{'A':[(0,62,4.6)],'B':[(0,55,2),(2.5,57,2.5)],'C':[(0.5,64,1.8),(3,65,2)]},
{'A':[(0,64,2),(2.5,62,2.5)],'B':[(0,60,4.6)],'C':[(0,67,3.5)]},
{'A':[(0,62,4.8)],'B':[(0,57,3.8)],'C':[(0,65,2.7)]},
{'A':[(0,62,3)],'B':[],'C':[(1,62,3.8)]},
]
events=[]
for i,(sec,line) in enumerate(phrases):
    at=0
    for tok in line.split():
        p,d,v=tok.split(':'); d=float(d)
        if v!='-':
            # The first section has breaths between fragments; second almost joins the durations.
            dur=d*(0.83 if sec=='I' else 0.98)
            amp=(0.76+0.06*np.sin((i*5+at)*1.7))*(0.82 if sec=='I' else 1)
            events.append((i*5+at,v,int(p),dur,float(amp),sec))
        at+=d
    assert abs(at-5)<1e-6,(i,at)
for i,row in enumerate(chorale):
    for v,seq in row.items():
        for j,(offset,p,d) in enumerate(seq):
            amp=(0.76-0.034*i)*(1.0 if j==0 else 0.85)
            events.append(((16+i)*5+offset,v,p,d,amp,'III'))
events.sort()
with (R/'score.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['start_quarter_beats','voice','midi_pitch','duration_quarter_beats','amplitude','section']);w.writerows(events)
# Three imagined instruments: a soft stopped reed, a nasal bowed string and a breathy flute.
# Common pitch material but distinct attack/release and spectral envelopes. No external samples.
length=125*beat+3.2; n=int(np.ceil(length*SR)); dry=np.zeros((n,2),dtype=np.float64)
pans={'A':-0.58,'B':0.05,'C':0.57}
profiles={'A':[1,.12,.26,.06,.12,.035,.045], 'B':[1,.58,.36,.24,.18,.12,.08,.05,.035], 'C':[1,.23,.095,.04,.012]}
for k,(start,v,p,d,amp,sec) in enumerate(events):
    t0=start*beat; dur=d*beat
    attack={'A':.028,'B':.065,'C':.035}[v]; release={'A':.095,'B':.18,'C':.12}[v]
    nn=int((dur+release)*SR); t=np.arange(nn)/SR
    a=np.minimum(attack,dur*.35); env=np.sin(np.pi/2*np.minimum(t/a,1))**2
    env*=np.exp(-.17*np.minimum(t,dur)); env*=np.cos(np.pi/2*np.clip((t-dur)/release,0,1))**2
    f=440*2**((p-69)/12); vibrato={'A':.0008,'B':.0024,'C':.0012}[v]
    fcurve=f*(1+vibrato*np.sin(2*np.pi*(4.1+0.23*(k%4))*t+0.9*k)+.0006*np.sin(2*np.pi*.7*t))
    phase=2*np.pi*np.cumsum(fcurve)/SR; signal=np.zeros(nn)
    for h,g in enumerate(profiles[v],1):
        if h*f>SR*.45: break
        # Bow brightness comes up after the fundamental; reed higher partials soften during attack.
        mod=1 if h==1 else (0.65+0.35*np.minimum(t/(a+.07),1))
        signal+=g*mod*np.sin(h*phase + (h-1)*.19)
    signal/=np.sqrt(sum(x*x for x in profiles[v]))
    rng=np.random.default_rng(6917+k); noise=rng.normal(0,1,nn); noise=np.r_[0,np.diff(noise)]
    breath={'A':.006,'B':.004,'C':.018}[v]
    signal=(signal+breath*noise)*env*amp*.23
    pan=pans[v]; left=np.sqrt((1-pan)/2);right=np.sqrt((1+pan)/2)
    st=int(round(t0*SR)); en=min(n,st+nn);dry[st:en]+=signal[:en-st,None]*np.array([left,right])
# A compact stereo room; delays are short and decorrelated, without repeated rhythmic echoes.
mix=dry.copy()
for delay,g,cross in [(0.033,.075,.15),(.057,.065,.35),(.089,.055,.65),(.143,.04,.35),(.227,.03,.6),(.341,.022,.75),(.497,.016,.5),(.731,.011,.5),(.96,.006,.5)]:
    j=int(delay*SR); mix[j:]+=g*(dry[:-j]*(1-cross)+dry[:-j,::-1]*cross)
peak=float(np.abs(mix).max()); mix*=.84/peak
pcm=np.round(mix*32767).astype('<i2'); wav=R/'render.wav'
with wave.open(str(wav),'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-codec:a','libmp3lame','-b:a','192k',str(P/'audio.mp3')],check=True)
wav.unlink()
encoded=base64.b64encode((P/'audio.mp3').read_bytes()).decode()
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El cuerpo de la frase</title><style>:root{color-scheme:light dark;background:#eeece4;color:#252420;font-family:Georgia,serif}body{margin:0;min-height:100svh;display:grid;place-items:center}main{width:min(34rem,calc(100% - 3rem));padding:3rem 0}h1{font-weight:normal;font-size:clamp(2rem,6vw,3.8rem);line-height:1.02;letter-spacing:-.025em;margin:0 0 2rem}audio{display:block;width:100%;margin:1.5rem 0}p{font-size:1rem;line-height:1.45;opacity:.72}@media(prefers-color-scheme:dark){:root{background:#1b1c1a;color:#e2e0d8}}</style></head><body><main><h1>El cuerpo de la frase</h1><audio controls preload="metadata" src="data:audio/mpeg;base64,'''+encoded+'''"></audio><p>Para tres voces imaginarias.</p></main></body></html>\n'''
(P/'index.html').write_text(html,encoding='utf-8')
print(f'events={len(events)} duration={n/SR:.3f} peak={np.abs(mix).max():.5f} rms={np.sqrt(np.mean(mix**2)):.5f}')

from pathlib import Path
import numpy as np, json, subprocess, wave, base64, tempfile
P=Path(__file__).resolve().parent
SR=44100
BPM=68
BEAT=60/BPM
DURATION=69
# Three voices; each entry is (beat in bar, MIDI pitch, velocity, duration in beats).
# Deliberate rests are written into the score. No algorithmic pitch choice.
M=[
[(0,62,.66,1), (1.5,69,.49,.5), (2.25,64,.44,.6)],
[(.25,65,.58,.8),(1.75,62,.46,.75)],
[(0,62,.61,.8),(1.5,69,.45,.5),(2.25,64,.43,.6)],
[(.25,65,.57,.8),(2,67,.38,.65)],
[(0,69,.62,.8),(1.25,72,.46,.7),(2.5,71,.40,.4)],
[(.5,67,.55,.75),(1.75,65,.48,.75)],
[(0,64,.60,1.1),(2,69,.45,.75)],
[(1,62,.43,1.4)],
[(0,63,.58,.75),(1.5,70,.47,.65),(2.25,65,.4,.6)],
[(.25,67,.55,.8),(1.75,63,.43,.8)],
[(0,63,.59,.8),(1,70,.52,.55),(2,72,.49,.6)],
[(.5,74,.63,.8),(1.5,72,.51,.7),(2.25,67,.43,.6)],
[(0,65,.56,1),(1.25,69,.48,.6),(2.5,67,.43,.5)],
[(.5,64,.5,.9),(2,65,.37,.7)],
[(0,62,.55,.9),(1.5,69,.42,.75)],
[],
[(.5,74,.40,.9),(2,76,.35,.7)],
[(.25,77,.46,.8),(1.75,74,.35,.8)],
[(0,72,.43,1),(2.25,69,.36,.6)],
[(1.25,67,.36,1)],
[(0,65,.47,.75),(1.5,69,.42,.8),(2.25,64,.37,.6)],
[(.25,62,.40,1.3)],
[(1.5,69,.31,.75)],
[(.25,62,.32,2)]
]
W=[
[(1,50,.46,.5)],[(0,50,.52,.5),(2.5,57,.38,.4)],
[(1,53,.43,.6)],[(0,55,.47,.5),(2.5,50,.34,.4)],
[(.75,48,.46,.6),(2,55,.41,.5)],[(1,53,.43,.5)],
[(0,57,.46,.5),(1.5,55,.34,.5)],[(0,50,.36,1)],
[(.75,51,.49,.5),(2,58,.42,.5)],[(0,51,.48,.5),(2.5,55,.36,.4)],
[(.75,55,.48,.5),(1.75,58,.44,.5),(2.5,60,.37,.4)],
[(0,62,.52,.5),(1.25,60,.40,.5),(2.25,55,.37,.5)],
[(.5,53,.45,.6),(2,48,.38,.5)],[(0,57,.38,.6),(2.5,55,.30,.4)],
[(.75,50,.40,.6)],[(0,50,.29,.6)],
[(1.5,57,.31,.6)],[(0,53,.35,.5),(2.5,50,.29,.4)],
[(1,48,.34,.5)],[(0,55,.32,.5)],
[(.75,53,.33,.5),(2,57,.29,.5)],[(0,50,.32,.5)],[],[]
]
# Sustained tones enter late, then withdraw. Pitches deliberately avoid doubling the bass everywhere.
S=[(5,0,60,.19,5),(6,1,65,.15,4),(8,0,58,.20,5),(9,1,65,.16,4),
(11,0,63,.17,4.5),(12,0,69,.18,4),(13,0,60,.13,4.5),
(16,0,57,.17,5.5),(17,1,64,.15,4.5),(19,0,60,.13,5.5),
(20,0,53,.15,5),(21,1,64,.11,5),(23,0,57,.10,4)]

def render():
    y=np.zeros((SR*DURATION,2),np.float64)
    rng=np.random.default_rng(4217)
    events=[]
    for voice, seq in [('metal',M),('wood',W)]:
        for b,bar in enumerate(seq):
            for beat,p,v,d in bar: events.append((voice,b,beat,p,v,d))
    events += [('bowed',*e) for e in S]
    events.sort(key=lambda e:(e[1]*3+e[2],e[0]))
    for voice,b,beat,p,v,d in events:
        f=440*2**((p-69)/12)
        start=round((.7+(b*3+beat)*BEAT)*SR)
        if voice=='metal':
            dur=2.8+d*.5; t=np.arange(round(SR*dur))/SR
            modes=[(1,1,.98),(2.002,.32,.53),(2.76,.16,.24),(4.05,.115,.17),(5.42,.05,.08)]
            a=sum(w*np.sin(2*np.pi*f*r*t+rng.uniform(-.15,.15))*np.exp(-t/(tau*(.7+d*.35))) for r,w,tau in modes if r*f<SR*.43)
            a*=1-np.exp(-t/.003)
            a+=rng.normal(0,.06,len(t))*np.exp(-t/.007)*(1-np.exp(-t/.0007))
            pan=-.31; gain=.24
        elif voice=='wood':
            t=np.arange(round(SR*1.7))/SR
            modes=[(1,1,.23),(3.01,.29,.10),(4.36,.18,.045),(7.1,.07,.018)]
            a=sum(w*np.sin(2*np.pi*f*r*t)*np.exp(-t/tau) for r,w,tau in modes if f*r<SR*.43)
            a*=1-np.exp(-t/.002)
            a+=rng.normal(0,.075,len(t))*np.exp(-t/.018)*(1-np.exp(-t/.001))
            pan=.36;gain=.33
        else:
            length=d*BEAT; t=np.arange(round(SR*(length+1.2)))/SR
            phase=2*np.pi*f*t+.35*np.sin(2*np.pi*4.1*t)
            a=(np.sin(phase)+.23*np.sin(phase*2+.9)+.10*np.sin(phase*3+1.7))
            a*=np.minimum(1,t/.65)**1.7*np.exp(-np.maximum(0,t-length)/.45)
            a*=.86+.14*np.sin(2*np.pi*.38*t+1)
            pan=.04;gain=.14
        a*=v*gain
        # Exact smooth termination, rather than truncation clicks.
        n=min(len(a),start+len(a),len(y)-start)
        a=a[:n].copy(); a[-min(1000,n):]*=np.linspace(1,0,min(1000,n))
        y[start:start+n,0]+=a*np.sqrt((1-pan)/2)
        y[start:start+n,1]+=a*np.sqrt((1+pan)/2)
    dry=y.copy()
    # Sparse short reflections, not a wash of long reverb.
    for ms,g,cross in [(24,.105,True),(39,.09,False),(67,.06,True),(117,.035,False),(193,.018,True)]:
        n=round(ms*SR/1000); y[n:]+=g*(dry[:-n,::-1] if cross else dry[:-n])
    y[-SR:]*=np.linspace(1,0,SR)[:,None]
    y*=.84/max(abs(y).max(),1e-9)
    return y,events

def build():
    y,events=render()
    (P/'score.json').write_text(json.dumps({'title':'A destiempo','tempo':BPM,'meter':'3/4','duration':DURATION,'events':[dict(voice=v,bar=b+1,beat=k,pitch=p,velocity=a,duration=d) for v,b,k,p,a,d in events]},ensure_ascii=False,indent=2)+'\n')
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'master.wav'
        with wave.open(str(wav),'wb') as w:
            w.setparams((2,2,SR,0,'NONE','not compressed')); w.writeframes(np.rint(y*32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k',str(P/'audio.mp3')],check=True)
    b64=base64.b64encode((P/'audio.mp3').read_bytes()).decode()
    html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A destiempo</title><style>
    *{box-sizing:border-box}body{margin:0;min-height:100svh;background:#e8e4da;color:#25221f;font-family:Georgia,serif;display:grid;place-items:center;padding:28px}main{width:min(100%,440px)}h1{font-size:clamp(36px,8vw,58px);line-height:1.05;font-weight:400;margin:0 0 1rem}p{font:14px/1.6 system-ui,sans-serif;letter-spacing:.025em;color:#5b554e;margin:0 0 36px}audio{width:100%;display:block} </style><main><h1>A destiempo</h1><p>Composición electroacústica · 1:09</p><audio controls preload="metadata" aria-label="A destiempo" src="data:audio/mpeg;base64,''' + b64 + '''"></audio></main></html>'''
    (P/'index.html').write_text(html)
if __name__=='__main__':build()

"""Original modal percussion composition; deterministic stereo render.
Requires Python 3, numpy, scipy and ffmpeg (libmp3lame). No samples.
"""
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
import subprocess, wave, json, tempfile
ROOT=Path(__file__).resolve().parent
SR=44100
DURATION=142
RNG=np.random.default_rng(624113)
mix=np.zeros((DURATION*SR,2), dtype=np.float64)
events=[]

def strike(t, voice, note, strength, pan):
    events.append([round(t,5),voice,note,round(strength,4),pan])

# Metric fabric: a seven-eighth-note cycle; the low voice neither duplicates
# nor consistently contradicts the upper voice. Notes at positions 0..6.
unit=.36
start=2.4
upper=[[(0,76,.74),(2,79,.55),(5,81,.68)],
       [(0,76,.70),(3,77,.56),(5,74,.61)],
       [(1,72,.58),(2,76,.57),(5,79,.73)],
       [(0,74,.67),(4,77,.61),(6,76,.38)]]
lower=[[(0,43,.78),(4,50,.48)],[(1,43,.72),(5,48,.55)],
       [(0,45,.68),(3,52,.44)],[(2,41,.75),(5,48,.60)]]
# First section: wooden pulse introduced by interruption, metal arrives later.
for bar in range(15):
    t=start+bar*7*unit
    for pos,n,v in lower[bar%4]:
        if bar==0 and pos!=0:continue
        strike(t+unit*pos+.012*np.sin(bar+pos), 'wood', n, v, -.26)
    if bar>1:
        for pos,n,v in upper[bar%4]:
            if bar in (2,3) and pos==5:continue
            strike(t+unit*pos+.018*np.sin(bar*1.8+pos), 'bell', n, v*(.76 if bar<6 else 1), .34)
    if bar in (6,7,10,11,13,14):
        for pos in ([1,3,6] if bar%2==0 else [0,2,4]):
            strike(t+unit*pos-.016,'skin',36,.32+(.16 if pos==6 else 0),-.05)
# Second section: same intervals recast into a long interlocking period.
start2=40.2
for bar in range(18):
    t=start2+bar*7*unit
    for pos,n,v in lower[(bar+1)%4]:
        if bar in (7,8,9,16) and pos<3:continue
        strike(t+unit*pos+.015*np.cos(pos+bar),'wood',n+(0 if bar<11 else -2),v,.17)
    # A five-unit phrase slides against the seven-unit lower meter.
    for pos in range(7):
        tick=bar*7+pos
        phase=tick%5
        if phase not in (0,2,3):continue
        if bar in (6,7) and phase==3:continue
        cell=(tick//5)%6
        n=[(74,77,81),(72,76,79),(71,74,77),(69,74,76),(72,77,81),(70,74,79)][cell][(0,2,3).index(phase)]
        strike(t+unit*pos+.009*np.sin(tick), 'bell', n, [.64,.40,.52][(0,2,3).index(phase)], -.36 if phase==0 else .36)
    for pos in (2,6):
        if bar%3!=1: strike(t+unit*pos+.025,'skin',34,.48 if pos==2 else .32,0)
    if bar in (3,8,12,14):
        strike(t+unit*4.5,'plate',55+bar%3,.45,.12)
# Drop the metric fabric, retain its pitches in irregular, longer spans.
# A low sustained beating is made by two independently tuned plates.
for t,n,v,p in [(87.4,53,.62,-.3),(89.1,55,.44,.35),(92.8,50,.70,.05),(95.5,53,.35,-.42),(100.0,55,.55,.25),(103.9,48,.65,-.12),(109.8,50,.50,.3),(116.1,53,.40,-.25),(126.0,48,.50,.2)]:
    strike(t,'plate',n,v,p)
for t,n,v,p in [(88.6,77,.40,.3),(91.8,74,.54,-.25),(92.05,76,.25,.4),(96.8,72,.50,.15),(99.3,79,.32,-.25),(103.5,77,.42,.4),(104.0,76,.28,-.2),(111.2,74,.46,.2),(114.7,72,.52,-.3),(123.0,69,.40,.1),(129.2,72,.34,-.22)]:
    strike(t,'bell',n,v,p)
# Pulse returns briefly, without the top line. Final two blows are separated
# by a missing beat and decay into the room, not a loop seam.
for t,n,v in [(108.0,43,.53),(109.44,50,.38),(110.52,43,.48),(112.32,48,.37),(114.12,41,.56),(116.64,48,.40),(119.52,43,.37),(121.68,50,.31),(130.4,43,.43),(134.0,43,.28)]:
    strike(t,'wood',n,v,-.12)
for t in (108.72,111.96,115.56,119.16):strike(t,'skin',34,.28,0)

def mode(f, t, decay, phase, amount):
    return amount*np.sin(2*np.pi*f*t+phase)*np.exp(-t/decay)

def synth(event):
    onset,voice,n,vel,pan=event
    f=440*2**((n-69)/12)
    if voice=='wood':
        duration=1.2; ratios=[1,2.76,5.35,8.91]; dec=[.24,.12,.055,.021]; amps=[1,.34,.17,.08]
    elif voice=='bell':
        duration=4.2; ratios=[1,2.01,2.74,4.08,5.43,7.02]; dec=[.92,.62,.36,.22,.16,.075]; amps=[1,.19,.32,.16,.12,.09]
    elif voice=='skin':
        duration=.65; ratios=[1,1.59,2.14,2.92,4.02]; dec=[.13,.087,.062,.034,.025]; amps=[1,.65,.35,.18,.09]
    else:
        duration=9; ratios=[1,1.0045,1.48,1.486,2.27,3.18,4.22]; dec=[2.6,2.9,1.8,2.2,1.2,.72,.36]; amps=[.57,.49,.28,.25,.22,.13,.11]
    t=np.arange(round(duration*SR))/SR
    sound=np.zeros_like(t)
    for ratio,d,a in zip(ratios,dec,amps):
        freq=f*ratio*(1+RNG.uniform(-.0016,.0016))
        sound+=mode(freq,t,d*(.82+.27*vel),0,a)
    # Short filtered strike noise, softer for metal plates.
    noise=RNG.normal(0,1,len(t)); noise=sosfilt(butter(2,[700,6500],fs=SR,btype='bandpass',output='sos'),noise)
    sound+=noise*np.exp(-t/(.014 if voice!='skin' else .032))*(.09 if voice=='plate' else .17)
    sound*=np.minimum(t/.002,1)*np.minimum((duration-t)/.035,1)
    sound*=vel*({'wood':.32,'bell':.16,'skin':.20,'plate':.16}[voice])
    # Pan position is a score parameter; a little opposite-side energy from early reflections.
    gains=np.sqrt([(1-pan)/2,(1+pan)/2]); a=int(onset*SR); b=min(a+len(sound),len(mix));mix[a:b]+=sound[:b-a,None]*gains

for event in sorted(events):synth(event)
# A small shared room, with a sparse diffuse tail. No external IR.
for c in range(2):
    t=np.arange(int(SR*1.8))/SR
    ir=np.zeros_like(t)
    for delay,gain in [(0.021,.15),(0.041,.095),(0.067,.065),(0.101,.038),(0.144,.03)]:
        ir[int((delay+c*.002)*SR)]=gain
    tail=sosfilt(butter(2,3600,fs=SR,output='sos'),RNG.normal(0,1,len(t)))*np.exp(-t/0.28)
    tail[:int(.028*SR)]=0;ir+=tail*.0022
    mix[:,c]+=fftconvolve(mix[:,c],ir,mode='full')[:len(mix)]
# Conservative global gain: preserve the written hierarchy; no compressor.
mix*=.82/max(np.max(np.abs(mix)),1e-9)
with tempfile.TemporaryDirectory() as tmp:
    wav=Path(tmp)/'render.wav'
    with wave.open(str(wav),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.round(mix*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k',str(ROOT/'audio.mp3')],check=True)
(ROOT/'score.json').write_text(json.dumps({'duration_seconds':DURATION,'sample_rate':SR,'events':sorted(events)},indent=1)+'\n')
print(json.dumps({'events':len(events),'peak':float(np.max(np.abs(mix))), 'rms':float(np.sqrt(np.mean(mix**2))), 'seconds':DURATION,'section_rms':[float(np.sqrt(np.mean(mix[int(a*SR):int(b*SR)]**2))) for a,b in [(2,40),(40,86),(87,108),(108,136)]]}))

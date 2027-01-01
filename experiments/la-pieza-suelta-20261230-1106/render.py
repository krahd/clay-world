"""La pieza suelta. Original synthetic percussion, no recorded samples.
Run in this directory: python render.py (numpy, scipy, ffmpeg).
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import wave, subprocess, json, base64, tempfile
ROOT=Path(__file__).resolve().parent
SR=44100; DURATION=73; rng=np.random.default_rng(341297)
score=json.loads((ROOT/'score.json').read_text())
out=np.zeros((SR*DURATION,2),np.float64)
# Modal frequencies and decay times; deliberate inharmonicity, not tuned pitches.
materials={
 'wood':([184,337,492,713,1101,1663,2433],[.16,.10,.075,.055,.036,.022,.013],[.62,.29,.23,.16,.12,.09,.05]),
 'rim':([391,623,1037,1481,2289,3223,4861,6891],[1.22,.79,.62,.48,.31,.20,.12,.065],[.18,.37,.26,.21,.18,.12,.09,.04]),
 'loose':([258,481,867,1202,1928,2931,4140],[.38,.24,.14,.11,.078,.043,.025],[.32,.29,.25,.17,.14,.10,.07]),
 'floor':([73,121,194,298,470,751],[.36,.23,.17,.12,.09,.045],[.44,.34,.25,.12,.075,.04])}
def strike(kind,weight,variation):
    freqs,decays,gains=materials[kind]; length=int(SR*max(decays)*6); t=np.arange(length)/SR
    signal=np.zeros(length)
    for f,d,g in zip(freqs,decays,gains):
        f*=1+variation*rng.uniform(-.006,.006)
        signal+=g*np.sin(2*np.pi*f*t+rng.uniform(-.25,.25))*np.exp(-t/(d*(.74+.26*weight)))
    noise=sosfilt(butter(2,[700,9500],btype='bandpass',fs=SR,output='sos'),rng.normal(size=length))
    signal+=noise*(.20 if kind!='floor' else .07)*np.exp(-t/(.005+.009*weight))
    return signal*np.minimum(1,t/.0017)*weight

def put(x,start,pan,amp=1):
    k=round(start*SR); n=min(len(x),len(out)-k)
    if n<=0:return
    a=(pan+1)*np.pi/4
    out[k:k+n,0]+=x[:n]*np.cos(a)*amp; out[k:k+n,1]+=x[:n]*np.sin(a)*amp

for ev in score['events']:
    time,kind,weight,pan=ev
    if kind=='roll':
        # A loose body bounces, first rapidly losing height, then scraping to rest.
        offset=0.; gap=.32; force=weight
        for i in range(22):
            put(strike('loose',force,1.4),time+offset,pan+(.1*np.sin(i*.59)))
            offset+=gap; gap*=.87; force*=.86
        n=int(SR*1.3); t=np.arange(n)/SR
        rasp=sosfilt(butter(2,[280,2800],btype='bandpass',fs=SR,output='sos'),rng.normal(size=n))
        put(rasp*(.5+.5*np.sin(2*np.pi*(19*t-5*t*t)))**2*np.sin(np.pi*t/1.3)**2*np.exp(-2*t),time+offset*.68,pan,weight*.12)
    else:
        put(strike(kind,weight,1),time,pan)
# A small asymmetric room: quiet direct reflections and a diffuse late tail.
# Delay taps are seconds, not an external sampled impulse response.
dry=out.copy()
for delay, gain, cross in [(.023,.12,.18),(.041,.10,.72),(.068,.083,.4),(.109,.055,.6),(.163,.036,.5),(.211,.026,.75)]:
    k=round(delay*SR); out[k:]+=gain*((1-cross)*dry[:-k]+cross*dry[:-k,::-1])
for ch in range(2):
    t=np.arange(int(SR*.72))/SR
    ir=sosfilt(butter(2,[150,4000],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))*np.exp(-t/.13)
    ir*=.045/np.sqrt(np.sum(ir*ir)); out[:,ch]+=fftconvolve(dry[:,ch],ir,mode='full')[:len(out)]
out*=.66/max(abs(out).max(),1e-9)
# Fade only the room tail, no loudness compression.
out[-SR:]*=np.linspace(1,0,SR)[:,None]
with tempfile.TemporaryDirectory() as td:
    wav=Path(td)/'master.wav'
    with wave.open(str(wav),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed')); w.writeframes(np.round(out*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k',str(ROOT/'audio.mp3')],check=True)
# Self-contained listening edition as well as separately addressable audio.
audio=base64.b64encode((ROOT/'audio.mp3').read_bytes()).decode()
(ROOT/'index.html').write_text((ROOT/'player-template.html').read_text().replace('@@AUDIO@@',audio),encoding='utf-8')
print('duration',DURATION,'peak',float(abs(out).max()),'rms',float(np.sqrt(np.mean(out*out))))

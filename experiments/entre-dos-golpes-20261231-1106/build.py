"""Original composition, rendered offline. Python 3, NumPy, SciPy, ffmpeg."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter
import subprocess, base64, tempfile

ROOT=Path(__file__).resolve().parent
SR=44100
P=.43
CYCLE=7*P
DURATION=121.0
rng=np.random.default_rng(10361)
y=np.zeros((round(DURATION*SR),2),dtype=np.float64)
events=[]

def put(s,start,amp,pan):
    k=round(start*SR); n=min(len(s),len(y)-k)
    if n<=0:return
    theta=(pan+1)*np.pi/4
    y[k:k+n,0]+=s[:n]*amp*np.cos(theta)
    y[k:k+n,1]+=s[:n]*amp*np.sin(theta)

def wood(start, pitch, amp, pan):
    t=np.arange(round(.22*SR))/SR
    s=np.zeros(len(t))
    for r,a,d in [(1,.66,.056),(1.76,.18,.031),(2.74,.12,.022),(4.09,.07,.014)]:
        s+=a*np.sin(2*np.pi*pitch*r*t)*np.exp(-t/d)
    noise=rng.normal(0,1,len(t)); noise=lfilter([1,-.85],[1],noise)
    s+=.10*noise*np.exp(-t/.009)
    s*=np.minimum(1,t/.0015)*np.minimum(1,(t[-1]-t)/.014)
    put(s,start,amp,pan);events.append((start,'wood',pitch,amp,pan))

def metal(start,pitch,amp,pan,decay,hardness):
    t=np.arange(round(min(8.5,decay*6)*SR))/SR
    s=np.zeros(len(t))
    # Detuned near-unisons give a slow internal beating; upper modes decay faster.
    for r,a,d in [(1,.46,1),(1.008,.29,.95),(2.003,.24,.62),(2.756,.13,.39),(4.11,.075,.20),(5.38,.04,.12)]:
        phase=2*np.pi*pitch*r*t
        s+=a*np.sin(phase)*np.exp(-t/(decay*d))
    s+=hardness*.11*lfilter([1,-.9],[1],rng.normal(0,1,len(t)))*np.exp(-t/.012)
    s*=np.minimum(1,t/(.006+.023*(1-hardness)))*np.minimum(1,(t[-1]-t)/.06)
    put(s,start,amp,pan);events.append((start,'metal',pitch,amp,pan))

# A: four articulations, 2+1+3+1 subdivisions. The pitch pair is held fixed.
# B: metal notes grow into the gaps, with an independent 3+2+2 articulation.
# C: after the wooden voice is absent the resonant line remains, with a return
# of the first rhythm as a single unaccompanied phrase. All times in seconds.
for b in range(37):
    t=1.1+b*CYCLE
    if b<26 or b==35:
        gain=1 if b<16 else max(.15,1-(b-16)*.094)
        if b==35:gain=.77
        for q,f,a in [(0,155,.62),(2,192,.26),(3,155,.40),(6,192,.24)]:
            # Hand-like dynamic variation, no timing jitter: preserve the metre.
            a*= [1,.86,.97,1.05][(b+q)%4]
            if b in (5,11,19) and q==6:a*=.49
            wood(t+q*P,f,a*gain,-.42 if f==155 else -.16)
    if 6<=b<=33:
        # Pitch phrases over four cycles, tuned ratios around 146.67 Hz.
        phrase=[(1,1.5),(1,1.125),(.9375,1.5),(1.125,1.3333333333),
                (1,1.5),(1,1.6875),(1.125,1.5),(.9375,1.3333333333)]
        lo,hi=phrase[(b-6)//3%len(phrase)]
        entrance=min(1,(b-5)/8)
        end=1 if b<30 else (34-b)/4
        level=entrance*end
        d=.55+1.25*min(1,(b-6)/15)
        # At first, isolated echoes; later three notes reveal the rival grouping.
        # 1,4,6 on the same grid, with phrase pickups at 0 after wood has gone.
        for q,r,a in [(1,lo,.25),(4,hi,.22),(6,lo*2,.115)]:
            if b<10 and q!=4:continue
            if b<14 and q==6:continue
            if b>=26 and q==1 and b%2==0:q=0
            if b in (17,23,29) and q==6:continue
            metal(t+q*P,146.6666667*r,a*level,.36 if q!=6 else .08,d,.62)
    if b in (20,22,24,26,28):
        # Low notes emerge in the decay, not a new beat. Counter-phrase.
        metal(t+5*P,110 if b!=26 else 123.75,.18,.04,2.05,.15)
# A single answer after the last wooden phrase; no fade imposed on the metre.
metal(111.95,146.6666667,.31,.25,2.25,.28)
# Small asymmetrical reflections (no long artificial wash).
dry=y.copy()
for delay,gain,cross in [(.023,.105,True),(.041,.07,False),(.079,.045,True),(.131,.022,False)]:
    n=round(delay*SR); y[n:]+=gain*(dry[:-n,::-1] if cross else dry[:-n])
y[:round(.02*SR)]*=np.linspace(0,1,round(.02*SR))[:,None]
y[-round(.35*SR):]*=np.linspace(1,0,round(.35*SR))[:,None]
peak=np.max(np.abs(y)); y*=.80/peak
assert np.isfinite(y).all()
with tempfile.TemporaryDirectory() as tmp:
    wav=Path(tmp)/'master.wav'
    wavfile.write(wav,SR,np.round(y*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','160k','-write_xing','1',str(ROOT/'entre-dos-golpes.mp3')],check=True)
(ROOT/'score.tsv').write_text('time_s\tvoice\tfrequency_hz\tamplitude\tpan\n'+''.join(f'{t:.3f}\t{v}\t{f:.5f}\t{a:.5f}\t{p:.2f}\n' for t,v,f,a,p in sorted(events)),encoding='utf-8')
encoded=base64.b64encode((ROOT/'entre-dos-golpes.mp3').read_bytes()).decode('ascii')
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Entre dos golpes</title><style>
:root{color-scheme:dark;background:#1a1918;color:#e5e1d9;font-family:Georgia,serif}body{min-height:100svh;margin:0;display:grid;place-items:center}main{box-sizing:border-box;width:min(100%,570px);padding:56px 32px}h1{font-size:clamp(2rem,7vw,3.4rem);font-weight:400;margin:0 0 18px;letter-spacing:-.04em}p{font:14px system-ui,sans-serif;color:#b9b6ae;margin:0 0 50px;line-height:1.6}audio{display:block;width:100%;margin:0}small{display:block;color:#aaa69f;font:12px system-ui,sans-serif;margin-top:28px}</style></head><body><main><h1>Entre dos golpes</h1><p>Composición electroacústica · 2:01</p><audio controls preload="metadata" aria-label="Entre dos golpes"><source type="audio/mpeg" src="data:audio/mpeg;base64,'''+encoded+'''">Tu navegador no reproduce este audio.</audio><small>Estéreo · Escuchar de principio a fin.</small></main></body></html>'''
(ROOT/'preview.html').write_text(html,encoding='utf-8')
print(f'{len(events)} events, {DURATION:.1f}s, pre-normalization peak {peak:.6f}, peak {np.max(np.abs(y)):.3f}, rms {np.sqrt(np.mean(y*y)):.5f}')
for k in range(0,120,15):
    s=y[k*SR:(k+15)*SR]; print(f'{k:03d}-{k+15:03d}s RMS {20*np.log10(np.sqrt(np.mean(s*s))+1e-12):.2f} dBFS')

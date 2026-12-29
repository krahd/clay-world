"""Render the score; no recordings or network. Python 3.10+, NumPy, SciPy, ffmpeg."""
import base64, json, pathlib, subprocess, sys, tempfile, wave
import numpy as np
from scipy.signal import fftconvolve
ROOT=pathlib.Path(__file__).resolve().parent
SR=32000

def tone(pitch, velocity, voice, seed):
    rng=np.random.default_rng(seed)
    f=440*2**((pitch-69)/12)
    duration=4.1 if voice=='a' else 5.0
    t=np.arange(round(duration*SR))/SR
    out=np.zeros_like(t)
    if voice=='a':
        # Plucked, slightly dispersive strings. Pluck position changes with attack.
        pos=.18+.055*rng.random()
        for k in range(1,19):
            freq=f*k*np.sqrt(1+0.00010*k*k)
            if freq>SR*.46: break
            amp=(np.sin(np.pi*k*pos)/k**1.17)*np.exp(-k*(1-velocity)*.10)
            decay=(1.40+0.45*velocity)/(1+.19*k**1.28)
            out+=amp*np.sin(2*np.pi*freq*t+rng.uniform(-.18,.18))*np.exp(-t/decay)
        attack=.0045
    else:
        # Low struck resonator with tuned fundamental and inharmonic upper modes.
        for ratio,amp,decay in [(1,1,1.85),(2.012,.24,.92),(2.76,.17,.52),(4.08,.11,.35),(5.42,.07,.23),(7.21,.045,.13)]:
            out+=amp*np.sin(2*np.pi*f*ratio*t+rng.uniform(-.12,.12))*np.exp(-t/decay)
        attack=.009
    # A very short contact sound, distinct from sustained modes.
    noise=rng.normal(0,1,len(t)); noise[1:]-=.85*noise[:-1]
    out+=.028*velocity*noise*np.exp(-t/(.012 if voice=='a' else .019))
    out*=(-np.expm1(-t/attack))*np.minimum(1,(duration-t)/.065)
    return out*velocity**1.45*.23

def render(score):
    beat=60/score['tempo']; bars=score['bars'];
    # Broad rubato at phrase boundaries; both players share a clock, not a grid.
    stretch=np.ones(len(bars));
    for i in [7,15,16,29,35,39]: stretch[i]=1.12
    for i in [20,21,22,23,24,25]: stretch[i]=.95
    times=np.r_[0,np.cumsum(stretch*beat*3)]
    n=round((times[-1]+6)*SR); dry=np.zeros((n,2)); events=[]
    for bi,bar in enumerate(bars):
        for voice in ('a','b'):
            for j,(offset,pitch,vel) in enumerate(bar[voice]):
                seed=31337+bi*137+j*17+(0 if voice=='a' else 5000)
                rng=np.random.default_rng(seed)
                delay=(.015 if voice=='b' else .0)+rng.uniform(-.019,.019)
                start=max(0,round((times[bi]+offset*beat*stretch[bi]+delay)*SR))
                sig=tone(pitch,vel,voice,seed)
                pan=-.38 if voice=='a' else .35
                pan+=rng.uniform(-.035,.035)
                gains=np.sqrt([(1-pan)/2,(1+pan)/2]);
                end=min(n,start+len(sig)); dry[start:end]+=sig[:end-start,None]*gains
                events.append((bi+1,voice,start/SR,pitch,vel))
    # A small asymmetric room: sparse early reflections and diffuse, short decay.
    rng=np.random.default_rng(992); rt=np.arange(round(1.75*SR))/SR
    mix=dry.copy()
    mono=dry.mean(axis=1)
    for c,early in enumerate([(0.029,.24),(0.041,.22)]):
        ir=rng.normal(0,1,len(rt))*np.exp(-rt*4.6)
        ir[:round(.055*SR)]=0; ir*=.12/np.sqrt(np.sum(ir**2))
        ir[round(early[0]*SR)]+=early[1]
        mix[:,c]+=fftconvolve(mono,ir)[:n]
    mix[-round(.4*SR):]*=np.linspace(1,0,round(.4*SR))[:,None]
    mix*=.84/max(abs(mix).max(),1e-12)
    return np.round(mix*32767).astype('<i2'),events

def main(dest):
    dest=pathlib.Path(dest).resolve(); dest.parent.mkdir(parents=True,exist_ok=True)
    score=json.loads((ROOT/'score.json').read_text()); pcm,events=render(score)
    wav=dest.with_suffix('.wav')
    with wave.open(str(wav),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    with tempfile.TemporaryDirectory() as td:
        mp3=pathlib.Path(td)/'score.mp3'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','160k','-write_xing','0','-id3v2_version','0',str(mp3)],check=True)
        data=base64.b64encode(mp3.read_bytes()).decode('ascii')
    dest.write_text((ROOT/'edition.html').read_text().replace('%%AUDIO%%',data),encoding='utf-8')
    print(f'{len(events)} attacks; {len(pcm)/SR:.3f}s; peak {abs(pcm.astype(int)).max()}; WAV {wav.stat().st_size} bytes')
if __name__=='__main__': main(sys.argv[1])

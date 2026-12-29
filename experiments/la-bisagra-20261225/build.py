"""Render the written score, then create a self-contained browser edition."""
import base64, pathlib, sys, subprocess, wave
import numpy as np
from score import EVENTS,DURATION
SR=44100
HERE=pathlib.Path(__file__).resolve().parent

def strike(voice,note,v,length,variant):
    f=440*2**((note-69)/12)
    t=np.arange(int(SR*min(6,length*3.3)))/SR
    # Distinct modal resonators; damping is faster in the higher modes.
    # The first modes of the metal are deliberately slightly non-harmonic.
    if voice=='metal':
        modes=[(1,.71,.65),(2.013,.23,.28),(3.07,.16,.16),(4.21,.09,.087),(6.74,.055,.038)]
        attack=.003; pan=-.20
    else:
        modes=[(1,.80,.23),(2.76,.27,.080),(5.13,.13,.039),(7.15,.055,.019)]
        attack=.002; pan=.20
    rng=np.random.default_rng(variant)
    y=np.zeros_like(t)
    for ratio,amp,decay in modes:
        phase=rng.uniform(-.15,.15)
        y+=amp*np.sin(2*np.pi*f*ratio*t+phase)*np.exp(-t/(decay*length))*min(1,.48+.78*v if ratio>2 else 1)
    y*=1-np.exp(-t/attack)
    # A short filtered mallet contact, deterministic per attack, not a sample.
    noise=rng.normal(0,1,len(t)); noise[1:]=noise[1:]-.9*noise[:-1]
    y+=noise*np.exp(-t/.0035)*(.034 if voice=='metal' else .059)*(1-np.exp(-t/.0005))
    y*=v*.34
    return np.stack([y*np.sqrt((1-pan)/2),y*np.sqrt((1+pan)/2)],axis=1)

def render(out):
    out.mkdir(parents=True,exist_ok=True)
    mix=np.zeros((SR*DURATION,2),dtype=np.float64)
    for i,(t,voice,n,v,l) in enumerate(EVENTS):
        y=strike(voice,n,v,l,i+247); start=round(t*SR)
        count=min(len(y),len(mix)-start);mix[start:start+count]+=y[:count]
    # Short sparse reflections, no sustained atmospheric bed.
    dry=mix.copy()
    for delay,gain,cross in [(0.029,.13,True),(.041,.09,False),(.077,.072,True),(.113,.047,False),(.173,.036,True),(.229,.023,False)]:
        k=round(delay*SR); mix[k:]+=gain*(dry[:-k,::-1] if cross else dry[:-k])
    mix[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]
    peak=np.max(np.abs(mix)); mix*=.83/peak
    pcm=np.round(mix*32767).astype('<i2')
    wav=out/'la-bisagra.wav'; mp3=out/'la-bisagra.mp3'
    with wave.open(str(wav),'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k',str(mp3)],check=True)
    html=(HERE/'template.html').read_text().replace('__AUDIO__',base64.b64encode(mp3.read_bytes()).decode('ascii'))
    (out/'la-bisagra.html').write_text(html,encoding='utf-8')
    print(f'{len(EVENTS)} strikes, {DURATION}s, rendered RMS {np.sqrt(np.mean(mix**2)):.4f}, peak {np.max(abs(mix)):.4f}')
if __name__=='__main__': render(pathlib.Path(sys.argv[1]))

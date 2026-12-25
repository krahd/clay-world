from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
from scipy.io.wavfile import write
import subprocess, sys, base64
from score import EVENTS,DURATION
SR=44100
# Modes of two fictive resonant objects, not samples or a simulation of a specific instrument.
MODES={'a':[(1,1,4.7),(2.003,.24,2.1),(2.91,.19,1.25),(4.17,.105,.57),(5.36,.075,.3),(7.12,.04,.19)],
       'b':[(1,1,5.3),(1.997,.23,2.6),(3.07,.17,1.45),(4.09,.11,.7),(5.62,.065,.36),(7.29,.035,.18)]}
def render():
    mix=np.zeros((DURATION*SR,2),dtype=np.float64)
    for i,(start,voice,n,amp,hard,damp) in enumerate(EVENTS):
        f=440*2**((n-69)/12)*(2**((-.95 if voice=='a' else 1.15)/1200))
        length=min(22,DURATION-start); t=np.arange(round(SR*length))/SR
        sig=np.zeros_like(t)
        for k,(ratio,gain,decay) in enumerate(MODES[voice]):
            # A short finite contact, then freely decaying partials. Softer contacts excite fewer high modes.
            attack=1-np.exp(-t/(.004+.007*(1-hard)))
            sig+=gain*(1 if k==0 else (.25+hard)**(k*.53))*attack*np.exp(-t/(decay*damp))*np.sin(2*np.pi*f*ratio*t)
        # Taper truncation, never abrupt cuts.
        sig*=np.minimum(1,(length-t)/.3)*amp
        pan=.26 if voice=='a' else .74
        idx=round(start*SR); mix[idx:idx+len(t),0]+=sig*np.cos(pan*np.pi/2);mix[idx:idx+len(t),1]+=sig*np.sin(pan*np.pi/2)
    # Sparse room reflections, cross-channel coupling and a low diffuse tail. Original deterministic IR.
    rng=np.random.default_rng(73513)
    irt=np.arange(SR*3)/SR
    for ch in range(2):
        ir=rng.normal(0,1,len(irt))*np.exp(-irt/0.44)
        ir[:round(SR*.025)]=0
        ir=np.convolve(ir,np.ones(13)/13,mode='same'); ir*=.045/np.linalg.norm(ir)
        wet=fftconvolve(mix[:,ch],ir,mode='full')[:len(mix)]
        mix[:,ch]+=wet
    # Short early cross reflections use a copy of the dry-plus-diffuse signal.
    copy=mix.copy()
    for ch in range(2):
        for delay,gain in [(.031,.10),(.079,.055),(.147,.028)]:
            d=round(delay*SR);mix[d:,ch]+=gain*copy[:-d,1-ch]
    mix[-SR*2:]*=np.linspace(1,0,SR*2)[:,None]
    mix*=.82/np.max(np.abs(mix))
    return np.round(mix*32767).astype('<i2')
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    write(out/'after-the-bell.wav',SR,render())
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(out/'after-the-bell.wav'),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k','-write_xing','0',str(out/'after-the-bell.mp3')],check=True)
    template=Path(__file__).with_name('template.html').read_text()
    (out/'after-the-bell.html').write_text(template.replace('AUDIO_BASE64',base64.b64encode((out/'after-the-bell.mp3').read_bytes()).decode()),encoding='utf-8')
if __name__=='__main__':main(Path(sys.argv[1]))

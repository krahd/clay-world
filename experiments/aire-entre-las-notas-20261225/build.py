"""Render an original fixed electroacoustic score. No sampled material."""
from pathlib import Path
import sys, json, wave, tempfile, subprocess, base64
import numpy as np
from scipy.signal import butter, sosfilt

HERE=Path(__file__).resolve().parent
SR=44100
SCORE=json.loads((HERE/'score.json').read_text())

def render(variant='selected'):
    rng=np.random.default_rng(251226)
    stereo=np.zeros((SR*SCORE['duration'],2), dtype=np.float64)
    for vi,voice in enumerate(SCORE['voices']):
        for ni,(start,duration,pitch,dynamic) in enumerate(voice['notes']):
            n=round(SR*duration); t=np.arange(n)/SR
            f=440*2**((pitch-69)/12)
            # Unequal deviations, slightly narrowed at the closing octave.
            cents=(-3.2 if vi==0 else 3.6)+rng.uniform(-1.3,1.3)
            if start>93: cents=(-2.0 if vi==0 else 2.8)
            drift=0.8*np.sin(2*np.pi*(0.26+0.031*ni)*t+rng.uniform(0,6.28))
            vibrato=(1.2 if vi==0 else 2.1)*np.sin(2*np.pi*(3.7+0.07*ni)*t+rng.uniform(0,6.28))
            vibrato*=np.clip((t-0.55)/1.2,0,1)
            phase=np.cumsum(2*np.pi*f*2**((cents+drift+vibrato)/1200)/SR)
            attack=min(duration*0.30,0.62+0.09*(ni%4)); release=min(duration*0.35,0.85+0.11*(ni%3))
            env=(np.sin(np.pi/2*np.minimum(t/attack,1))**2)* (np.sin(np.pi/2*np.minimum((duration-t)/release,1))**2)
            swell=0.68+0.32*np.sin(np.pi*t/duration)**0.8
            shape=env*swell*(1+0.045*np.sin(2*np.pi*(0.6+ni*0.023)*t+rng.uniform(0,6.28)))
            signal=np.zeros(n)
            for k in range(1,19):
                hz=k*f
                # Formants vary slowly with breath pressure; low voice is darker.
                if vi==0:
                    weight=(0.37+0.76*np.exp(-0.5*((hz-620)/240)**2)+0.19*np.exp(-0.5*((hz-1450)/400)**2))/k**0.90
                else:
                    weight=(0.22+0.54*np.exp(-0.5*((hz-850)/360)**2)+0.39*np.exp(-0.5*((hz-1850)/580)**2))/k**0.79
                if variant=='bright': weight*=k**0.45
                weight*=1+(0.12 if k>1 else 0.04)*np.sin(np.pi*t/duration + k*0.29)
                signal+=weight*np.sin(k*phase + rng.uniform(0,2*np.pi))
            noise=sosfilt(butter(2,[700,3600],btype='bandpass',fs=SR,output='sos'),rng.standard_normal(n))
            signal+=noise*(0.010 if vi==0 else 0.018)*(0.6+0.4*np.exp(-t/0.7))
            signal*=shape*dynamic
            offset=round(start*SR)
            p=0.31 if vi==0 else 0.68
            stereo[offset:offset+n]+=signal[:,None]*np.array([np.cos(p*np.pi/2),np.sin(p*np.pi/2)])
    # Small fixed stereo room, no long wash. All reflections decay before end.
    dry=stereo.copy()
    for delay,gain,cross in [(0.019,0.11,False),(0.037,0.12,True),(0.061,0.08,True),(0.089,0.065,False),(0.139,0.042,True),(0.231,0.023,False)]:
        d=round(delay*SR); stereo[d:]+=gain*dry[:-d,::-1] if cross else gain*dry[:-d]
    # Conservative fixed peak normalization; no compression.
    stereo*=0.78/np.max(np.abs(stereo))
    return np.rint(stereo*32767).astype('<i2')

def main():
    html,mp3=map(Path,sys.argv[1:3]); variant=sys.argv[3] if len(sys.argv)>3 else 'selected'
    pcm=render(variant)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'master.wav'
        with wave.open(str(wav),'wb') as w:
            w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k','-write_xing','1',str(mp3)],check=True)
    html.write_text((HERE/'template.html').read_text().replace('@AUDIO@',base64.b64encode(mp3.read_bytes()).decode()),encoding='utf-8')
if __name__=='__main__':main()

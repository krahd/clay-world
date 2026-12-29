"""Render an original deterministic stereo master and standalone listening page."""
import argparse,base64,json,math,subprocess,wave,tempfile
from pathlib import Path
import numpy as np
from score import score
SR=44100

def midi(n): return 440*2**((n-69)/12)
def render(kind,pitch,amp,rng):
    dur={'skin':.78,'wood':.21,'metal':2.8,'low':1.9,'brush':1.1}[kind]
    t=np.arange(round(dur*SR))/SR
    noise=rng.normal(0,1,t.size); hp=np.r_[0,np.diff(noise)]
    def modal(f,ratios,levels,decays):
        out=np.zeros_like(t)
        for ratio,l,d in zip(ratios,levels,decays):
            out+=l*np.sin(2*np.pi*f*ratio*t+rng.uniform(-.2,.2))*np.exp(-t/d)
        return out
    if kind=='skin':
        # A skin-like drop in fundamental over the first ~45ms.
        f=62+12*amp+rng.uniform(-1.5,1.5)
        phase=2*np.pi*(f*t+36*.027*(1-np.exp(-t/.027)))
        y=.86*np.sin(phase)*np.exp(-t/.19)+modal(f,[1.59,2.14,2.91,4.7],[.26,.16,.12,.09],[.10,.075,.043,.019])
        y+=.17*hp*np.exp(-t/.007)
    elif kind=='wood':
        y=modal(480+rng.uniform(-24,24),[1,1.79,2.83,4.31],[.70,.26,.15,.08],[.029,.018,.012,.006])+.10*hp*np.exp(-t/.004)
    elif kind=='metal':
        f=midi(pitch)
        y=modal(f,[1,2.005,2.765,4.11,5.39,7.08],[.64,.19,.15,.095,.07,.04],[.74,.42,.16,.09,.055,.025])
        y+=.055*hp*np.exp(-t/.007)
    elif kind=='low':
        f=midi(pitch)/2
        y=modal(f,[1,2,3.01,4.01],[.83,.27,.09,.04],[.47,.25,.12,.09])
    else:
        y=.14*hp*(1-np.exp(-t/.07))*np.exp(-t/.19)*(.60+.40*np.sin(2*np.pi*13*t)**2)
    y*=np.minimum(1,t/.0025)*np.minimum(1,(dur-t)/.015)
    return y*amp

def main():
    ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);ap.add_argument('--wav',type=Path);ap.add_argument('--events',type=Path);a=ap.parse_args()
    events,bars,duration=score(); rng=np.random.default_rng(26122607)
    dry=np.zeros((math.ceil(duration*SR),2),dtype=np.float64)
    gains={'skin':.64,'wood':.38,'metal':.39,'low':.47,'brush':.35}
    pans={'skin':-.08,'wood':-.55,'metal':.52,'low':0,'brush':.29}
    for tm,kind,amp,pitch in events:
        y=render(kind,pitch,amp,rng)*gains[kind];p=pans[kind]+rng.uniform(-.05,.05)
        stereo=np.array([math.cos((p+1)*math.pi/4),math.sin((p+1)*math.pi/4)])
        start=round(tm*SR);end=min(start+len(y),len(dry));dry[start:end]+=y[:end-start,None]*stereo
    # Short, quiet early reflections; no washy long reverb.
    mix=dry.copy()
    for delay,gain,swap in [(17,.095,True),(29,.073,False),(43,.064,True),(71,.044,False),(113,.025,True),(181,.014,False)]:
        n=round(delay*SR/1000);mix[n:]+=gain*dry[:-n,::-1 if swap else 1]
    mix*=.88/max(np.max(np.abs(mix)),.01)
    pcm=np.rint(mix*32767).astype('<i2')
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);wav=a.wav or d/'master.wav';mp3=d/'master.mp3'
        with wave.open(str(wav),'wb') as w:
            w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-codec:a','libmp3lame','-b:a','160k','-map_metadata','-1',str(mp3)],check=True)
        payload=base64.b64encode(mp3.read_bytes()).decode('ascii')
        html=Path(__file__).with_name('template.html').read_text().replace('AUDIO_PAYLOAD',payload)
        a.output.write_text(html)
    if a.events: a.events.write_text(json.dumps({'sample_rate':SR,'duration':duration,'bars':bars,'events':events},indent=2))
    print(json.dumps({'seconds':len(pcm)/SR,'events':len(events),'peak_dbfs':20*math.log10(np.max(np.abs(mix))),'rms_dbfs':20*math.log10(np.sqrt(np.mean(mix**2))),'bars':len(bars)}))
if __name__=='__main__': main()

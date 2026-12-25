"""Render the original acoustic composition to deterministic PCM and a standalone player."""
import base64, pathlib, sys, wave, subprocess, tempfile
import numpy as np
from score import DURATION, EVENTS, RESONANCES
SR=48000
# Resonator banks: frequency ratio, relative level, exponential time constant.
BANKS = (
 ((1,.74,1.85),(2.004,.30,.87),(3.009,.16,.41),(4.19,.10,.20),(6.47,.062,.095),(9.2,.035,.054)),
 ((1,.52,3.35),(1.0024,.36,3.75),(2.009,.29,1.65),(2.76,.17,1.03),(4.083,.11,.48),(5.39,.065,.25),(8.29,.035,.10)),
)
def hz(midi):return 440*2**((midi-69)/12)
def place(out, s, start, pan):
    i=round(start*SR); s=s[:len(out)-i]
    theta=(pan+1)*np.pi/4
    out[i:i+len(s),0]+=s*np.cos(theta)
    out[i:i+len(s),1]+=s*np.sin(theta)
def strike(pitch, force, obj, seed):
    t=np.arange(round(SR*(11.5 if obj==1 else 7.0)))/SR
    f=hz(pitch); rng=np.random.default_rng(seed); s=np.zeros(len(t))
    for ratio,level,decay in BANKS[obj]:
        # Force alters brightness, not merely volume. Small departures from harmonicity are fixed per strike.
        detune=1+rng.uniform(-.00065,.00065)
        attack=.0015 + .0015*(1-force)
        s+=level*(.40+force)**(ratio**.32)*np.sin(2*np.pi*f*ratio*detune*t)*np.exp(-t/decay)*(1-np.exp(-t/attack))
    n=rng.normal(0,1,len(t)); n=np.r_[0,np.diff(n)]
    s+=n*.033*np.exp(-t/.013)*(1-np.exp(-t/.0006))
    s*=force*np.minimum(1,(t[-1]-t)/.18)
    return s

def render():
    direct=np.zeros((round(DURATION*SR),2),dtype=np.float64)
    for k,(time,pitch,force,obj) in enumerate(EVENTS):
        s=strike(pitch,force,obj,19340+k)
        # The initial placement is stable; the crossing occurs in the central phrase.
        p=(-.69 if obj==0 else .69)
        if 43<=time<=88.34:
            p*=np.cos(np.pi*(time-43)/45.34)
        elif time>88.34:p=-p
        place(direct,s,time,p)
    for start,dur,pitch,amp,obj in RESONANCES:
        t=np.arange(round(dur*SR))/SR
        env=np.sin(np.pi*t/dur)**2
        f=hz(pitch)
        s=amp*env*(np.sin(2*np.pi*f*t)+.34*np.sin(2*np.pi*f*2.002*t))
        place(direct,s,start, -.26 if obj==0 else .26)
    # A small fixed reflection field. No long artificial wash or stochastic runtime processing.
    out=direct.copy()
    for sec,g,swap in [(0.019,.105,True),(.031,.08,False),(.049,-.047,True),(.081,.04,False),(.127,.027,True),(.193,-.018,True),(.311,.012,False)]:
        n=round(sec*SR); out[n:]+=g*(direct[:-n,::-1] if swap else direct[:-n])
    out*=.78/max(np.max(np.abs(out)),1e-12)
    pcm=np.rint(out*32767).astype('<i2')
    return pcm

def main(html, mp3):
    pcm=render()
    with tempfile.TemporaryDirectory() as d:
        wav=pathlib.Path(d)/'score.wav'
        with wave.open(str(wav),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-fflags','+bitexact','-c:a','libmp3lame','-b:a','160k','-write_xing','0','-id3v2_version','0',str(mp3)],check=True)
    encoded=base64.b64encode(pathlib.Path(mp3).read_bytes()).decode('ascii')
    template=pathlib.Path(__file__).with_name('template.html').read_text()
    pathlib.Path(html).write_text(template.replace('@AUDIO@',encoded),encoding='utf-8')
if __name__=='__main__': main(*sys.argv[1:])

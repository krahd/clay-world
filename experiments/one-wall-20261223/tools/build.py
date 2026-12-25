from pathlib import Path
import sys,io,wave,base64
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import events,PULSE,RATE,DURATION
ROOT=Path(__file__).resolve().parents[1]

def render():
    rng=np.random.default_rng(231226)
    n=round(RATE*DURATION); mix=np.zeros((n,2),dtype=np.float64)
    t=np.arange(round(RATE*.78))/RATE
    for tick,side,v in events():
        # Idealised plates/wooden cavities: inharmonic modes, no MIDI notes.
        modes=([(132,.52,.16),(214,.43,.11),(381,.28,.065),(617,.16,.042),(1127,.09,.024),(1910,.055,.012)] if side=='near' else [(96,.62,.21),(178,.32,.13),(283,.24,.08),(457,.10,.054),(786,.035,.025)])
        x=np.zeros(len(t)); stretch=1+rng.uniform(-.018,.018)
        for f,a,d in modes:
            x+=a*np.sin(2*np.pi*f*stretch*t)*np.exp(-t/d)
        noise=rng.normal(size=len(t)); contact=np.diff(noise,prepend=0)
        if side=='behind':
            contact=np.convolve(noise,np.ones(17)/17,mode='same')
        x+=(.09 if side=='near' else .025)*contact*np.exp(-t/.008)
        x*=v*np.minimum(1,t/.002)*np.minimum(1,(.78-t)/.04)
        # A is to the right and close; B is diffuse and attenuated.
        taps=([(0,.41,.83),(.014,.20,.10),(.039,.07,.12),(.083,.045,.035),(.147,.025,.025)] if side=='near' else [(.006,.50,.26),(.029,.16,.20),(.061,.12,.08),(.12,.04,.07),(.203,.025,.025)])
        for delay,l,r in taps:
            i=round((tick*PULSE+delay)*RATE); k=min(n-i,len(x))
            if k>0:mix[i:i+k,0]+=x[:k]*l;mix[i:i+k,1]+=x[:k]*r
    mix*=.81/np.max(np.abs(mix))
    pcm=np.rint(mix*32767).astype('<i2')
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm.tobytes())
    return out.getvalue(),pcm

def build(path):
    data,_=render(); template=(ROOT/'template.html').read_text()
    assert template.count('__AUDIO__')==1
    Path(path).write_text(template.replace('__AUDIO__',base64.b64encode(data).decode('ascii')),encoding='utf-8')
    return data
if __name__=='__main__':
    data=build(sys.argv[1]);
    if len(sys.argv)>2:Path(sys.argv[2]).write_bytes(data)

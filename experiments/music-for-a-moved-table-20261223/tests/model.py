import hashlib,sys,tempfile,wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from synth import RATE,DURATION,render
from score import A,B,C,K,events,BARS,BEAT
assert len(A)==len(B)==len(C)==BARS
for part in (A,B,C):
    for bar in part:
        for t,p,v,d in bar:
            assert 0<=t<4 and 30<=p<=90 and 0<v<=1 and 0<d<=5
assert len(events())==155
assert max(e[0]*BEAT+e[4]+1.55 for e in events())<DURATION
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'a.wav';q=Path(d)/'b.wav';render(p);render(q)
    assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest()
    with wave.open(str(p),'rb') as f:
        assert f.getnchannels()==2 and f.getsampwidth()==2 and f.getframerate()==RATE
        assert f.getnframes()==round(DURATION*RATE)
        x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2).astype(float)/32767
        assert .80<np.abs(x).max()<.85
        assert .04<np.sqrt(np.mean(x*x))<.25
        assert np.sqrt(np.mean((x[:,0]-x[:,1])**2))>.01
        assert np.max(np.abs(x[-int(.25*RATE):]))<.001
        print('deterministic PCM, stereo distinction, nonclipping peak, final silence; duration and score bounds passed')

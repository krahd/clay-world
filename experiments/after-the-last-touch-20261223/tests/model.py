import pathlib,sys,hashlib,io,wave
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from render import render,SR,DURATION,CONTACTS
raw,mix,near,body=render()
with wave.open(io.BytesIO(raw)) as w: assert w.getparams()[:4]==(2,2,SR,SR*DURATION)
assert np.isfinite(mix).all() and 0.869<np.max(abs(mix))<.871
assert np.max(abs(mix[-1]))==0
assert np.max(abs(near[67*SR:]))<1e-8
assert np.sqrt(np.mean(body[70*SR:76*SR]**2))>0.001
assert np.sqrt(np.mean((mix[:,0]-mix[:,1])**2))>0.001
assert max(t+d for t,d,*_ in CONTACTS)<67
for t in range(0,84,7):
    q=mix[t*SR:(t+7)*SR]; print(t,round(float(np.sqrt(np.mean(q*q))),5))
print('WAV sha256',hashlib.sha256(raw).hexdigest())
print('PASS: duration, finite samples, peak, independent stereo, unexcited residual, ending')

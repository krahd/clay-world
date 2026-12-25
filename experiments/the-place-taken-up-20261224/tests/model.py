from pathlib import Path
import sys,io,wave,hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from sound import renders,wav_bytes,SR,PERIOD,DURATION
x,a,b,d,s=renders(); y=d*s
assert x.shape==(DURATION*SR,) and y.shape==(DURATION*SR,2)
for i in range(1,4): assert np.array_equal(x[:PERIOD*SR],x[i*PERIOD*SR:(i+1)*PERIOD*SR])
assert np.max(np.abs(a-b-d))<1e-12
assert np.max(np.abs(y))<=.68000001
assert np.max(np.abs(y[35*SR:]))==0 and np.max(np.abs(x[36*SR:]))>.1
assert np.all(np.isfinite(y))
assert np.max(np.abs(y[:,0]-y[:,1]))>.1
rms=[float(np.sqrt(np.mean(y[i*PERIOD*SR:(i+1)*PERIOD*SR]**2))) for i in range(4)]
assert all(v>.005 for v in rms[:3]) and rms[3]==0
f=wav_bytes(y)
with wave.open(io.BytesIO(f),'rb') as w:
    assert (w.getnchannels(),w.getframerate(),w.getsampwidth(),w.getnframes())==(2,SR,2,DURATION*SR)
print('Exact dry repetition; reflection difference; peak',np.max(np.abs(y)), 'section RMS',rms, 'WAV SHA256',hashlib.sha256(f).hexdigest())

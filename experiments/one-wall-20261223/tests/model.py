from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import *
from tools.build import render
import numpy as np
E=events(); assert len(E)==79, len(E)
assert len({(t,s) for t,s,v in E})==len(E)
assert all(0<=t*PULSE<DURATION-.9 and 0<v<=1 for t,s,v in E)
assert [t for t,s,v in E if s=='near' and t>=70]==[77,78,80,82,83]
assert [t for t,s,v in E if s=='behind' and t>=70]==[91]
a,p=render();b,q=render();assert a==b and np.array_equal(p,q)
assert p.shape==(896000,2) and 26000<np.max(np.abs(p.astype(int)))<27000
assert np.any(p[:,0]!=p[:,1]) and not p[-int(.7*RATE):].any()
print(len(E),'events; exact deterministic stereo PCM;',hashlib.sha256(a).hexdigest())

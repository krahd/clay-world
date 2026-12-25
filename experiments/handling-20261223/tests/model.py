import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import field,W,H
import numpy as np
z,m,c,b,k=field(); z2,m2,c2,b2,k2=field()
assert z.shape==(H,W) and c.shape==(H,W,3)
assert np.array_equal(z,z2) and np.array_equal(c,c2)
assert np.all(np.isfinite(z)) and np.all(z[m==0]==0)
assert 0.3<np.mean(m>.5)<.85 and np.max(k)>.99
assert np.max(z)>10 and np.std(z[(m>.99)&(k>.7)])>.3
print('PASS deterministic surface, silhouette and impression coverage',np.sum(m>.5),float(np.max(z)))

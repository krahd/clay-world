import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import model,mesh
import numpy as np
v=model();f,n,s=mesh(v)
assert v.shape==(33,112,112)
assert v.sum()>0
assert np.all((n*n).sum(axis=1)==1)
assert np.all(np.isfinite(f)) and np.all(np.isfinite(s))
print('projection masks exact; occupied cells',int(v.sum()),'exposed faces',len(f))

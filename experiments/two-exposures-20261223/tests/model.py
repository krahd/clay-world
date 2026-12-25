import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import position,render,W,H
# Every time has exactly one centre. Continuous movement, symmetric endpoints.
t=np.linspace(0,1,10001);p=position(t)
assert np.all(np.diff(p)>=-1e-12) and np.max(np.abs(p+position(1-t)))<1e-10
assert abs(p[0]+1.17)<1e-10 and abs(p[-1]-1.17)<1e-10 and abs(p[5000])<1e-10
# Deterministic small render; the exposure direction changes actual sampled rays.
a=render(1,120,90,1);b=render(-1,120,90,1)
assert np.array_equal(a,render(1,120,90,1))
assert a.shape==(90,120,3) and np.count_nonzero(a!=b)>200
for name in ['first','second']:
    with Image.open(Path(__file__).resolve().parents[1]/'plates'/f'{name}.png') as im:
        assert im.size==(W,H) and im.mode=='RGB'
print('single-chair trajectory, directional sampling, deterministic small render and plate dimensions passed')

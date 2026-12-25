import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import pair,W,H
import numpy as np
first,second,order,shifts,bounds=pair()
a,b=np.asarray(first),np.asarray(second)
assert a.shape==b.shape==(H,W,3)
assert np.mean(np.any(a!=b,axis=2))>.8
# Recover the entire first image exactly, without a statistical proxy.
widths=np.diff(bounds);assert np.all(widths>0)
assert sorted(order.tolist())==list(range(len(widths)))
assert np.all(shifts>0) and np.all(shifts<H)
restored={};offset=0
for i in order:
    w=widths[i];restored[i]=np.roll(b[:,offset:offset+w],-int(shifts[i]),axis=0);offset+=w
assert offset==W
assert np.array_equal(a,np.concatenate([restored[i] for i in range(len(widths))],axis=1))
print(f'{len(widths)} board strips; all {W*H:,} RGB pixels recovered exactly')

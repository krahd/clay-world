import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import render as r
r.set_num_threads(8);old=r.base.makefield();new=r.folded(old)
outer=r.outer_field()
# Compare occupied exterior support, not signed-distance values at inner interfaces.
assert np.array_equal(np.minimum(old[...,0],old[...,1])<0,outer<0)
assert np.array_equal(np.minimum(new[...,0],new[...,1])<0,outer<0)
a,b=r.stats(old),r.stats(new)
assert a['overlap']==b['overlap']==0 and a['occupied']==b['occupied']
assert b['components']==1 and b['cast']==b['largest']
assert 0.4<b['cast']/a['cast']<0.7
print(json.dumps({'original':a,'fold':b,'same_exterior_voxel_occupancy':True}))

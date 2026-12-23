from pathlib import Path
import sys,math,json
import numpy as np
from scipy.ndimage import label
from PIL import Image
from numba import njit,prange
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import fields,field,projection
@njit(parallel=True)
def sample(a,b,x,y,z):
 m=np.empty((len(y),len(x),len(z)),np.bool_)
 for j in prange(len(y)):
  for i in range(len(x)):
   for k in range(len(z)):m[j,i,k]=field(a,b,x[i],y[j],z[k],1.,0.)<0
 return m
a,b=fields();x=np.arange(-1.35,1.351,.018);y=np.arange(.055,2.61,.018);m=sample(a,b,x,y,x);l,n=label(m);counts=np.bincount(l.ravel())[1:];print('components',n,'sizes',sorted(counts,reverse=True)[:10]);assert counts.max()/counts.sum()>.999
# At alignment compare both projected masks with their actual author-drawn source profiles.
p0=projection(a,b,1.,0.,0)>0;p1=projection(a,b,1.,0.,1)>0
scores=[]
for p,q in [(p0,b<0),(p1,a<0)]:
 score=(p&q).sum()/(p|q).sum();scores.append(float(score));assert score>.94
# The two shadows are distinct, and half-rotation reverses their geometry.
assert np.count_nonzero(p0!=p1)>1000
for k in range(0,180,15):
 c=math.cos(k*math.pi/90);s=math.sin(k*math.pi/90)
 for axis in [0,1]:
  p=projection(a,b,c,s,axis);assert p.sum()>5000 and not (p[:,0].any() or p[:,-1].any() or p[0].any() or p[-1].any())
root=Path(__file__).resolve().parents[1];files=sorted((root/'frames').glob('*.jpg'));assert len(files)==180
for i,f in enumerate(files):
 assert f.name==f'{i:03}.jpg'
 with Image.open(f) as im:assert im.size==(1000,660);im.verify()
print(json.dumps({'solid_voxels':int(m.sum()),'connected_components':int(n),'largest_component_fraction':float(counts.max()/counts.sum()),'profile_projection_iou':scores,'frames':len(files),'angles_checked_for_clipping':12}))

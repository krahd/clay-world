import sys,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import render as r
q=np.linspace(0,1,10001)
p=r.position(q)
assert np.all(np.diff(p)>=-1e-12) and abs(p[0]+.24)<1e-10 and abs(p[-1]-1.4)<1e-10
assert np.allclose(r.sun(q),r.sun(q[0]))
# Independently classify exact centre rays of the image. Distinguish floor
# occlusion from visible chair geometry; no segmentation of colour pixels.
w,h=300,198
col=np.arange(w,dtype=np.float32)+.5; row=np.arange(h,dtype=np.float32)+.5
x,y=np.meshgrid((col/w-.5)*1.06,(.5-row/h)*1.06*h/w)
d=(r.F+x[...,None]*r.R+y[...,None]*r.U).astype(np.float32);d/=np.linalg.norm(d,axis=-1,keepdims=True)
t=np.broadcast_to(col[None,:]/w,x.shape)
shift=np.stack([r.position(t),np.zeros_like(t),np.full_like(t,.55)],axis=-1).astype(np.float32)
dist,mat,n=r.intersect(r.CAM,d,shift);pt=r.CAM+d*np.where(np.isfinite(dist),dist,0)[...,None]; pp=pt+n*.002
floor=(mat==1)&(~r.shadow(pp,pp+r.sun(t)*18,shift));chair=(mat==4)|(mat==5)
assert chair[:,:w//2].sum()==0 and chair[:,w//2:].sum()>500
assert floor[:,:int(w*.4)].sum()>500 and floor[:,w//2:].sum()>500
assert floor[:,int(w*.42):int(w*.46)].sum()==0
print('Visible chair pixels left/right:',chair[:,:w//2].sum(),chair[:,w//2:].sum(),'shadow pixels left/right:',floor[:,:int(w*.4)].sum(),floor[:,w//2:].sum())
a=r.render(1,100,66,1);b=r.render(1,100,66,1);assert np.array_equal(a,b)
assert not np.array_equal(a,r.render(0,100,66,1))
plate=Path(__file__).resolve().parents[1]/'plates/first.png';assert Image.open(plate).size==(1200,792)
assert hashlib.sha256(plate.read_bytes()).hexdigest()==(Path(__file__).resolve().parents[1]/'plate.sha256').read_text().strip()
print('trajectory, fixed light, detached floor shadow, small repeat and full plate passed')

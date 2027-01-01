from pathlib import Path
import base64, io
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from skimage.graph import MCP_Geometric
from PIL import Image

p=Path(__file__).resolve().parent
H,W=780,560
rng=np.random.default_rng(39126)
y,x=np.mgrid[:H,:W]
def noise(sy,sx):
    n=gaussian_filter(rng.standard_normal((H,W)),(sy,sx),mode='reflect')
    return n/(n.std()+1e-9)
# A heterogeneous, directionally fibrous substrate. The travel-time field
# is a weighted graph distance, not a physical liquid simulation.
large=noise(45,33); mid=noise(16,8); fiber=noise(19,.85); grain=noise(.55,.45)
conductivity=np.exp(.26*large+.20*mid+.19*fiber+.08*grain)
# Areas of sizing resist penetration; no pre-drawn contour is supplied.
resist=1+1.9*np.exp(-((x-277-.11*(H-y)) / 47)**2-((y-410)/195)**2)
cost=resist/conductivity
cost*=1+.30*(H-y)/H
# Four uneven contacts, different reservoirs. A shared graph, not a mask of hills.
arrival=np.full((H,W),np.inf); capacity=np.zeros((H,W))
for center,width,delay,budget in [(94,23,0,520),(207,11,6,325),(360,30,2,645),(472,10,15,365)]:
    points=[(H-1,i) for i in range(center-width,center+width+1)]
    d,_=MCP_Geometric(cost,sampling=(1.0,2.4)).find_costs(points)
    a=delay+d*.102
    # Solvent is exhausted at finite travel cost. Pigment fades near limit.
    c=np.clip((budget-d)/55,0,1)
    valid=(c>0)&(a<arrival)
    arrival[valid]=a[valid]
    capacity=np.maximum(capacity,c)
# A small high-frequency roughness at the visible front.
arrival=np.where(np.isfinite(arrival),np.maximum(0,arrival+.24*grain),255)
# Retain the exact wetting topology. In this edition, sediment is more
# isotropic and locally gathers at the exhausted solvent boundary.
# This is a pictorial deposition model, not a fluid-dynamics solver.
cloud=noise(11,13); small=noise(2.1,2.5); pores=noise(.65,.7)
edge=distance_transform_edt(capacity>.18)
# Strongest sediment lies a little inside the wet boundary, not on the contour itself.
rim=np.exp(-((edge-3.8-.8*small)/2.5)**2)*np.clip(.82+.18*cloud,0,1.2)*(edge>0)
# Broken drying marks are locally retained; there is no uniformly periodic contour.
a0=gaussian_filter(np.minimum(arrival,100),1.1)
marks=np.exp(-((np.mod(a0+1.1*cloud,9.5)-5.3)/.68)**2)*np.clip(.22+.35*cloud+.15*small,0,.9)
loading=np.clip((.44+.025*mid+.018*fiber+.035*small+.03*pores+.045*cloud)*capacity + .75*rim*np.sqrt(capacity)+.25*marks*capacity,0,1)
texture=np.clip(128+9*grain+5*small+4*large,0,255).astype('uint8')
a=np.minimum(np.round(arrival*512),65535).astype('uint16')
# Raw, interleaved little endian arrival, deposit, paper; no browser colour conversion.
packed=np.stack([a&255,a>>8,np.round(loading*255),texture],axis=-1).astype('uint8')
data=base64.b64encode(packed.tobytes()).decode('ascii')
html=(p/'template.html').read_text(encoding='utf-8').replace('__WIDTH__',str(W)).replace('__HEIGHT__',str(H)).replace('__MAP__',data)
(p/'preview.html').write_text(html,encoding='utf-8')

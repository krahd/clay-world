from pathlib import Path
import base64, io
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
P=Path(__file__).resolve().parent
W,H=1000,720
rng=np.random.default_rng(7321)
y,x=np.mgrid[0:H,0:W].astype(float)
def noise(s):
    a=gaussian_filter(rng.normal(size=(H,W)),s)
    return a/(a.std()+1e-9)
coarse=noise(45); mid=noise(9); fine=noise(1.3); grain=rng.normal(size=(H,W))
# The original paint, protected by an absent frame; no image is painted inside it.
xx=(x-516)+.014*(y-321); yy=(y-321)-.014*(x-516)
edge=np.maximum(abs(xx)-175,abs(yy)-141)+1.6*noise(3)
mask=1/(1+np.exp(np.clip(edge/2.1,-60,60)))
# A narrow band of darker dust at the rim, with intermittent small abrasion.
rim=np.exp(-((edge-2.5)/2.3)**2)*(.7+.22*mid)
base=np.array([181.,172.,155.])[None,None,:]+(coarse*3.4+mid*1.8+fine*1.35+grain*1.35)[...,None]
base+=mask[...,None]*np.array([9.,12.,17.])-rim[...,None]*np.array([2.5,3.,3.])
# Small plaster blemishes, hand-selected in placement.
for cx,cy,rx,ry,depth in [(282,487,15,7,4),(738,180,17,3,3),(793,522,7,4,4),(451,169,3,3,11),(507,167,2.2,2.8,42),(601,169,1.8,2.2,13),(137,365,3,12,3),(714,453,3,4,8),(520,171,8,2,3),(487,495,9,2,2)]:
    e=((x-cx)/rx)**2+((y-cy)/ry)**2
    base-=np.exp(-e)[...,None]*depth
# Subtle unevenness of paint, including a lower left rubbed patch.
base-=np.exp(-(((x-180)/210)**2+((y-645)/130)**2))[...,None]*3
def encode(a):
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB')
    buf=io.BytesIO(); im.save(buf,format='PNG',optimize=True)
    return base64.b64encode(buf.getvalue()).decode()
# A warm direct-light plate preserves the material variation, rather than screening it out.
lit=base*np.array([1.25,1.20,1.12])+np.array([3.,1.,0.])
html=(P/'template.html').read_text().replace('__WALL__',encode(base)).replace('__LIT__',encode(lit))
(P/'preview.html').write_text(html)

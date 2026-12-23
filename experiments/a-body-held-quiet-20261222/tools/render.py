"""Generate original procedural relief and signed circular membrane mode samples."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.special import jv, jn_zeros
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]; N=400
rng=np.random.default_rng(90212)
y,x=np.mgrid[-1:1:complex(N),-1:1:complex(N)]
# A slightly asymmetrical slab, rendered from an orthographic view.
a=np.arctan2(y,x); r=np.hypot(x,y); outline=.87+.022*np.sin(3*a+.8)+.014*np.sin(5*a-1.2)+.009*np.sin(8*a)
rho=r/outline; mask=rho<=1
noise=lambda s: gaussian_filter(rng.normal(size=(N,N)),s)
coarse=noise(12);coarse/=coarse.std();fine=noise(1.2);fine/=fine.std(); micro=rng.normal(size=(N,N))
height=.055*np.sqrt(np.maximum(0,1-rho**8))+.0032*coarse+.0008*fine+.00022*micro
# shallow hand-compression striations, interrupted and non-concentric
height+=.0009*np.sin(91*(x*.43+y*.9)+2*coarse)*np.exp(-((x+.18)/.65)**2)*np.exp(-((y-.12)/.75)**2)
dy,dx=np.gradient(height,2/(N-1)); norm=np.sqrt(1+dx*dx+dy*dy)
light=np.clip((.76+.48*dx+.42*dy)/norm,0,1)
base=np.stack([125+9*coarse+4*fine,64+5*coarse+2*fine,43+4*coarse+2*fine],axis=-1)*(.62+.58*light[...,None]); base=np.clip(base,0,255)
# signed modes, angular degeneracies separated by orientation; actual ratios
spec=[(1,1,.32),(2,1,-.38),(0,2,0),(3,1,.65),(1,2,-.23),(4,1,.15),(2,2,.92)]
roots=[float(jn_zeros(m,k)[-1]) for m,k,t in spec]; modes=[]
for (m,k,t),root in zip(spec,roots):
 f=jv(m,root*np.minimum(rho,1))*np.cos(m*(a-t)); f[~mask]=0; f/=np.max(np.abs(f));modes.append(f)
# Stored packed per pixel: alpha, base RGB, signed mode samples (int8 offset 128), grain threshold.
alpha=np.clip((1-rho)*N*.35+.5,0,1)*255
# Fine particulate irregularity: high frequency grain, not artificial contour strokes.
grain=np.clip(128+32*micro+15*fine+10*coarse,0,255)
fields=np.concatenate([alpha[...,None],base,np.stack(modes,axis=-1)*126+128,grain[...,None],(np.clip((1-rho)*13,0,1)*255)[...,None]],axis=-1).astype(np.uint8)
(P/'assets'/'field.bin').write_bytes(fields.tobytes())
(P/'modes.json').write_text(json.dumps({'size':N,'modes':[{'m':m,'k':k,'angle':t,'root':root,'frequency':round(108*root/roots[0],7)} for (m,k,t),root in zip(spec,roots)]},indent=2)+'\n')

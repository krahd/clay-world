"""Original procedural surface, from the same score used by the audio engine."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
root=Path(__file__).resolve().parents[1]
score=json.loads((root/'score.json').read_text())
N=1100
rng=np.random.default_rng(21856)
y,x=np.mgrid[-1:1:complex(N),-1:1:complex(N)]
r=np.hypot(x,y); t=np.arctan2(y,x); q=t/(2*np.pi)%1
edge=.954+.013*np.sin(3*t+.2)+.008*np.sin(7*t+1.4)+.004*np.sin(17*t)
# Multi-scale tooling, irregular clay body, pores.
def noise(sigma):
 a=gaussian_filter(rng.standard_normal((N,N)).astype(np.float32),sigma);return a/(a.std()+1e-8)
n0=noise(.65); n1=noise(2.4); n2=noise(10); n3=noise(34)
height=.16*np.sqrt(np.clip(1-(r/edge)**2,0,1))+.014*n3+.00065*n1+.00022*n0
height+=.00036*np.sin(263*r+1.3*np.sin(5*t)+.7*n2)+.00018*np.sin(445*r+.8*n3)
# A shallow, unglazed thumb-well and thick irregular lip.
height-=.045*np.exp(-(r/.165)**4); height+=.024*np.exp(-((r-(edge-.027))/.021)**2)
color=np.zeros((N,N,3)); color[:]=[127,69,49]
slip=np.clip(.40+.29*n3+.08*n2+.20*np.sin(2*t+4*r),0,1)
color+=slip[...,None]*np.array([98,87,65]);color+=(n0*1.5+n1*1.7+n2*2.5)[...,None];color-=np.clip(-n3-.35,0,1)[...,None]*np.array([17,10,4])
# Separate narrow bands, scored marks deeply cut into the turning-tool ridges.
for i,ring in enumerate(score['rings']):
 rr=ring['r']+.005*np.sin(3*t+ring['phase'])+.003*np.sin(7*t+ring['phase'])
 dr=r-rr
 channel=np.exp(-(dr/.017)**2)
 ridge=np.exp(-((np.abs(dr)-.023)/.008)**2)
 height+=.009*ridge-.017*channel
 color-=channel[...,None]*np.array([30,23,16]);color+=ridge[...,None]*np.array([19,15,9]);
 for a,amp in ring['events']:
  dt=(q-a+.5)%1-.5
  # marks are tangentially narrow with uneven radial reach
  u=(dr-.002*np.sin(900*dt))/(.019+.014*amp)
  v=(dt*2*np.pi*ring['r'])/(.0038+.004*amp)
  mark=np.exp(-(u**4+v*v))
  height-=.028*amp*mark; color-=mark[...,None]*np.array([52,38,24])*amp
# fine specks, iron inclusions and light abrasion
pores=np.maximum(0,n0-1.7); height-=.0004*pores; color-=pores[...,None]*np.array([6,5,4]);
# Height field lighting, fixed relative to viewer. Soft diffuse and reflected light.
dy,dx=np.gradient(height,2/(N-1)); normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
light=np.array([-.48,-.62,.72]);light/=np.linalg.norm(light)
diff=np.maximum(0,normal@light);ref=np.maximum(0,normal@np.array([.57,.5,.65]));shade=.66+.51*diff+.13*ref
# perimeter darkening and diffuse sheen
shade*=1-.25*np.clip((r/edge-.96)/.04,0,1)
color=color*shade[...,None]+np.maximum(0,diff-.65)[...,None]*np.array([6,4,2]);
a=np.clip((edge-r)*N/2,0,1); rgba=np.dstack([np.clip(color,0,255),a*255]).astype('uint8')
Image.fromarray(rgba,'RGBA').save(sys.argv[1] if len(sys.argv)>1 else root/'assets/plate.png',optimize=True)

"""Original procedural wall and ceramic weight, no external imagery."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; A.mkdir(exist_ok=True)
rng=np.random.default_rng(716)
def noise(shape, cell):
 h,w=shape
 a=rng.normal(size=(max(2,h//cell+2),max(2,w//cell+2)))
 a=zoom(a,(h/a.shape[0],w/a.shape[1]),order=3)[:h,:w]
 return (a-a.mean())/(a.std()+1e-9)
W,H=1440,960
y,x=np.mgrid[0:H,0:W]; X=x/W; Y=y/H
# Low-angle light on an imperfect, chalk-plaster wall. No decorative borders.
light=np.exp(-(((X-.27)/.69)**2+((Y-.22)/.84)**2)*.78)
low=noise((H,W),220); middle=noise((H,W),45); high=noise((H,W),7); grain=rng.normal(size=(H,W))
base=37+143*light+4.1*low+2.1*middle+1.25*high+1.4*grain
wall=np.stack([base*1.065+3,base*.991+2,base*.865+4],-1)
Image.fromarray(np.uint8(np.clip(wall,0,255))).save(A/'wall.jpg',quality=96,subsampling=0)
# Sculpted irregular, elongated pebble, hand-pressed groove, asymmetric outline.
N=620; y,x=np.mgrid[0:N,0:N]; X=(x-N*.5)/(N*.33); Y=(y-N*.5)/(N*.42)
a=np.arctan2(Y,X); r=np.sqrt((X+.05*Y)**2+Y**2)
outline=1+.054*np.sin(3*a+.5)+.034*np.cos(5*a-.7)+.016*np.sin(9*a+1.2)+.007*np.cos(16*a)
r=r/outline; mask=r<1
z=np.sqrt(np.maximum(0,1-r*r))*.69
# Broad thumb depression, two soft folding ridges and small pores.
z-=.115*np.exp(-((X+.23+.17*Y)**2/.036+(Y+.03)**2/.22))*mask
z+=.033*np.sin(Y*8+X*4)*np.exp(-((X-.3)**2+(Y+.2)**2)/.55)*mask
z+=.014*noise((N,N),80)*mask+.0045*noise((N,N),23)*mask+.0018*noise((N,N),8)*mask
pore=rng.random((N,N)); pits=gaussian_filter((pore<.009).astype(float),1.6); z-=.055*pits*mask
# Slope in object space, light from upper left and front.
dy,dx=np.gradient(z,1/(N*.42),1/(N*.33)); normals=np.stack([-dx,-dy,np.ones_like(z)],-1); normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
L=np.array([-.64,-.53,.55]); L/=np.linalg.norm(L); lam=np.maximum(0,normals@L)
fill=np.maximum(0,normals@np.array([.48,.36,.69])); glint=np.maximum(0,normals@np.array([-.35,-.3,.888]))**28
mottle=1+.095*noise((N,N),95)+.042*noise((N,N),22)+.022*noise((N,N),5)+.015*rng.normal(size=(N,N))
col=np.array([151,88,63]); illum=(.22+.89*lam+.12*fill)*mottle
rgb=col[None,None,:]*illum[:,:,None]+glint[:,:,None]*np.array([22,17,11]); rgb-=pits[:,:,None]*35
# Feather only the silhouette at subpixel scale.
alpha=np.clip((1-r)*N*.34,0,1); rgba=np.dstack([np.clip(rgb,0,255),alpha*255]).astype('uint8'); Image.fromarray(rgba).save(A/'weight.png',optimize=True)
# Shadow derives from the exact same silhouette; projected wall shadow softened.
shadow=np.zeros_like(rgba);shadow[:,:,:3]=[34,26,22]; shadow[:,:,3]=np.asarray(Image.fromarray(rgba[:,:,3]).filter(ImageFilter.GaussianBlur(4.4)))
Image.fromarray(shadow).save(A/'shadow.png',optimize=True)

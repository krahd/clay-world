"""Create original ink-density field and paper. No external source images."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
W,H=1320,860
rng=np.random.default_rng(1277)
x,y=np.meshgrid(np.linspace(0,1,W),np.linspace(0,1,H))
def noise(w,h,seed):
    a=np.random.default_rng(seed).uniform(0,255,(h,w)).astype('uint8')
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC),dtype=float)/255-.5
n=noise(47,32,21); n2=noise(135,80,22); n3=noise(9,6,23)
# A low horizon, three distant ridgelines, dark near land; mirrored shapes dissolve in water.
waterline=.565
ridge1=.47-.105*np.exp(-((x-.12)/.19)**2)-.035*np.exp(-((x-.75)/.22)**2)+.016*np.sin(19*x)+.009*np.sin(51*x)+.009*n
ridge2=.54-.065*np.exp(-((x-.09)/.20)**2)-.11*np.exp(-((x-.94)/.21)**2)+.013*np.sin(13*x+.3)+.011*np.sin(38*x)+.012*n
ridge3=.62-.30*np.exp(-np.abs((x-.40)/.13)**1.55)-.075*np.exp(-((x-.50)/.12)**2)+.017*np.sin(63*x)+.011*np.sin(143*x)+.014*n
ink=np.clip(.015+.033*(1-y)+.023*n3+.025*n,0,1)
# Clouds in dry upper sky, mostly untouched paper.
cloud=np.exp(-((y-(.17+.028*np.sin(6*x)))/.035)**2)*np.clip(.42+1.5*n3+.45*n,0,1)
ink+=cloud*.09
# Mountain surfaces differ in opacity and texture; each breaks into the next.
for ridge,base in [(ridge1,.19),(ridge2,.37),(ridge3,.85)]:
    mask=(y>=ridge)&(y<waterline)
    depth=np.clip((y-ridge)/np.maximum(.01,waterline-ridge),0,1)
    relief=.11*np.sin(118*x+33*y+8*n)+.09*np.sin(190*x-54*y+7*n2)
    val=np.clip(base*(.65+.34*depth)+relief*(.3+depth*.7)+.10*n2+.15*n,0,1)
    ink=np.where(mask,val,ink)
# Narrow shoreline.
ink=np.maximum(ink,.68*np.exp(-((y-waterline)/.0024)**2)*(.45+.5*np.sin(x*21+2)**2))
# Reflection: vertical reversal with a laterally travelling, widening ripple.
ix=np.clip(((x+.007*np.sin(y*340+8*x)+.003*np.sin(y*670+32*x))*(W-1)).astype(int),0,W-1)
iy=np.clip(((2*waterline-y)*(H-1)).astype(int),0,H-1)
reflection=ink[iy,ix]
wave=.5+.5*np.sin(y*570+10*np.sin(x*5)+3*n)
ripple=np.clip(.72+.5*wave+.25*n2,0,1)
fade=np.exp(-4.7*(y-waterline))
water=(.012+.55*reflection*fade*ripple+.13*wave**8*(.25+.75*(y-waterline)/.435)+.045*n2)
ink=np.where(y>waterline,water,ink)
# A near promontory in the lower right cuts across the water and reflects faintly.
edge=.94-.16*np.exp(-((x-.99)/.18)**2)+.012*np.sin(53*x)+.012*n
near=(x>.66)&(y>edge)&(y<.98)
near &= (x>.74+(y-.87)*.33)
ink=np.where(near,np.clip(.77+.14*n+.09*n2+.07*np.sin(100*x-63*y),0,1),ink)
# Edition has a deliberately open left side and unmarked margins.
ink=np.clip(ink,0,.92)
Image.fromarray(np.rint(ink*255).astype('uint8')).save(ROOT/'assets/ink.png',optimize=True)
# Warm paper with quiet grain, not faux ceramic.
grain=rng.normal(0,1.4,(H,W))+noise(26,17,33)*4+noise(240,160,34)*2
paper=np.stack([np.clip(c+grain,0,255) for c in (229,224,211)],axis=-1).astype('uint8')
Image.fromarray(paper).save(ROOT/'assets/paper.jpg',quality=94,subsampling=0,optimize=True)

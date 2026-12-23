"""Original procedural relief renderer. Exact assets supplied; no font bundled."""
import argparse, hashlib, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT=Path(__file__).resolve().parents[1]
W,H=960,680
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
PHRASE='There is room for one more.'
N=144

def setup(style='pale'):
    rng=np.random.default_rng(623)
    y,x=np.mgrid[:H,:W].astype(np.float32)
    def noise(s):
        a=rng.normal(size=(max(2,H//s),max(2,W//s))).astype(np.float32)
        return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
    big=noise(88); mid=noise(19); fine=noise(4); grit=rng.normal(size=(H,W)).astype(np.float32)
    # Rounded irregular slab. Its outline is independent from the words.
    dx=np.abs(x-480)-345; dy=np.abs(y-340)-241
    sdf=np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-21
    sdf+=2.4*big+1.15*mid+0.4*fine
    cover=np.clip(0.5-sdf,0,1)
    edge=np.clip(-sdf/25,0,1)
    height=15*(edge*edge*(3-2*edge))+0.57*big+0.24*mid+0.11*fine
    # Very fine pores, not a marbled overlay.
    pores=np.maximum(0,-fine-1.25)*0.10+np.maximum(0,-grit-2.1)*0.12
    height-=pores
    tint=3.5*big+2.2*mid+2.0*fine+1.1*grit
    if style=='red': base=np.array([158,93,70],np.float32)
    else: base=np.array([193,168,139],np.float32)
    bg=(np.array([35,33,31],np.float32)[None,None,:]+(0.7*big+0.7*mid+0.65*grit)[...,None])
    shadow=gaussian_filter(cover,11)
    shadow=np.roll(np.roll(shadow,9,axis=0),6,axis=1)
    bg-=shadow[...,None]*22
    # Exact words rendered once to a high resolution mask, then compressed.
    font=ImageFont.truetype(FONT,128)
    box=font.getbbox(PHRASE)
    im=Image.new('L',(box[2]-box[0]+12,box[3]-box[1]+12)); d=ImageDraw.Draw(im)
    d.text((6-box[0],6-box[1]),PHRASE,font=font,fill=255)
    glyph=np.asarray(im.resize((614,43),Image.Resampling.LANCZOS),dtype=np.float32)/255
    # Slightly variable pressure inside each character.
    return y,x,cover,height,tint,bg,base,glyph,big,mid,fine

def draw(st, count, style='pale'):
    y,x,cover,height,tint,bg,base,glyph,big,mid,fine=st
    # The available writing surface is finite. No phrase is removed from the model.
    # As the count grows, the same words are increasingly vertically compressed.
    spacing=min(61.,420/count)
    field=spacing*count
    start=340-field/2
    ink_h=min(43.,spacing*.77)
    mask=np.zeros_like(y)
    # Integrate the sub-pixel row pitch, avoiding invented coarse Moire bands.
    for off in (-.375,-.125,.125,.375):
        local=(y+off-start)/spacing
        row=np.floor(local).astype(np.int32)
        frac=local-row
        yy=(frac*spacing-(spacing-ink_h)/2)/ink_h*(glyph.shape[0]-1)
        xx=x-173+0.5*mid+0.25*fine+1.5*np.sin(row*2.31)+0.7*np.cos(row*1.11)
        a=map_coordinates(glyph,[yy,xx],order=1,mode='constant',cval=0,prefilter=False)
        mask+=.25*a*((row>=0)&(row<count))
    # The grooves do not become black ink. Light is computed from the surface.
    mask=gaussian_filter(mask,0.45)
    depth=2.2*mask*(1+0.045*big+0.025*mid)*min(1,spacing/9)
    # The edges flatten at subpixel pitch rather than inventing moire patterns.
    h=height-depth
    gy,gx=np.gradient(h)
    normal=1/np.sqrt(1+gx*gx+gy*gy)
    illumination=(0.64+(+gx*.52+gy*.73+.55)*normal*.55)
    ambient=1-0.26*mask
    v=(base[None,None,:]+tint[...,None])*illumination[...,None]*ambient[...,None]
    v=np.clip(v,0,255)
    out=bg*(1-cover[...,None])+v*cover[...,None]
    return Image.fromarray(np.clip(out,0,255).astype('uint8'))

def count_at(i):
    # A temporal progression from a single legible statement to a texture of statements.
    return i+1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sample',action='store_true');p.add_argument('--style',default='red',choices=['pale','red']);p.add_argument('--output',type=Path,default=ROOT/'assets');a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);st=setup(a.style)
    indices=[0,5,15,47,143] if a.sample else list(range(N))
    for i in indices: draw(st,count_at(i),a.style).save(a.output/f'{i:03}.jpg',quality=88,subsampling=0,optimize=True)
    print('font SHA256',hashlib.sha256(Path(FONT).read_bytes()).hexdigest())

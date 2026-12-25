"""Deterministic digital print suite. Python 3, Pillow and NumPy."""
from pathlib import Path
import sys, io, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W,H=760,1060

def plate():
    rng=np.random.default_rng(541812)
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    # Continuous, slightly irregular scribed paths in an etched plate.
    # A compressed fold emerges from the line spacing, not an outline.
    for k in range(242):
        u=(k-20)/202
        jitter=rng.normal(0,1.4)
        pts=[]
        for y in range(-50,H+55,3):
            v=y/H
            seam=.51+.14*np.sin(2.1*np.pi*v+.6)+.035*np.sin(7*v)
            a=u-seam
            # local shear and compression around a moving fold
            x=(u-.26*np.tanh(a*4.8)*np.exp(-((v-.52)/.39)**2)+.15*np.sin(3.2*v+u*4.1)+.04*np.sin(14*v+u*9))*W
            x+=jitter+1.15*np.sin(y*.027+k*.71)+.58*np.sin(y*.089+k*.38)
            pts.append((x,y))
        # irregular stop/start: individual grooves wear out in the matrix
        for j in range(0,len(pts)-1):
            x,y=pts[j]; v=y/H
            opening=.12+.22*v+.085*np.sin(v*9+1)
            # a second discontinuity, oblique and tapered, interrupts the fold
            crack=.034*(.4+.6*np.sin(np.pi*np.clip(v,0,1))**2)
            if abs(x/W-opening)<crack and .10<v<.85: continue
            if rng.random()<.009: continue
            width=int(1+(rng.random()<.24)+(abs(u-.50)<.13 and rng.random()<.55))
            d.line([pts[j],pts[j+1]],fill=int(rng.integers(155,256)),width=width)
    # Short intersecting cuts, concentrated at the lower fold.
    for k in range(1100):
        y=rng.normal(H*.72,H*.11); x=rng.normal(W*.60,W*.13)
        if not(0<x<W and 0<y<H):continue
        length=rng.uniform(2,24)
        d.line([(x,y),(x+length,y-length*.75)],fill=int(rng.integers(65,165)),width=1)
    return np.array(im,dtype=np.float32)/255

def render():
    plate_ink=plate()
    rng=np.random.default_rng(2821)
    yy,xx=np.mgrid[0:H,0:W]; x=xx/W; y=yy/H
    # Same physical matrix for all impressions, progressively depleted.
    # Contact differs across the three sheets; no independent drawing.
    sheets=[]
    for i in range(3):
        n=rng.random((H,W))
        if i==0:
            pressure=.94-.88*np.exp(-((x-.78)/.48)**2-((y-.14)/.38)**2)
        elif i==1:
            pressure=.88-.81*np.exp(-((x-.15)/.46)**2-((y-.81)/.38)**2)
        else:
            pressure=.91-.66*np.exp(-((x-.65)/.35)**2-((y-.50)/.28)**2)
        pressure*=.91+.09*np.sin(x*16-y*11+i)
        # locally variable retained pigment and transfer
        take=plate_ink*pressure*(.64+.36*n)
        plate_ink=np.clip(plate_ink-take*.87,0,1)
        # Modest dot gain on the receiving sheet and grain in the ink.
        gain=np.array(Image.fromarray(np.uint8(np.clip(take,0,1)*255)).filter(ImageFilter.GaussianBlur(.57)),dtype=np.float32)/255
        density=np.clip(take*2.0+gain*.65,0,1)
        grain=rng.normal(0,1.35,(H,W))
        paper=np.array([244.,240.,228.])[None,None,:]+grain[:,:,None]
        ink=np.array([26.,29.,29.])[None,None,:]
        rgb=np.uint8(np.clip(paper*(1-density[:,:,None])+ink*density[:,:,None],0,255))
        sheets.append(Image.fromarray(rgb))
    return sheets

def main():
    sheets=render()
    gap=60; margin=90
    out=Image.new('RGB',(W*3+gap*2+margin*2,H+margin*2),(244,240,228))
    for i,sheet in enumerate(sheets):out.paste(sheet,(margin+i*(W+gap),margin))
    buf=io.BytesIO();out.save(buf,format='PNG',compress_level=9)
    data=buf.getvalue(); dst=Path(sys.argv[1]); html=(Path(__file__).parent/'template.html').read_text()
    for i,sheet in enumerate(sheets):
        b=io.BytesIO(); sheet.save(b,format='PNG',compress_level=9)
        html=html.replace(f'@@SHEET{i+1}@@',base64.b64encode(b.getvalue()).decode())
    dst.write_text(html,encoding='utf-8')
    if len(sys.argv)>2:Path(sys.argv[2]).write_bytes(data)
if __name__=='__main__':main()

"""One continuous non-crossing pen path, density as light. No external assets."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H=720,940
N=190

def field():
    im=Image.new('L',(W+1,H+1),124); d=ImageDraw.Draw(im)
    # A room seen obliquely. Values are desired ink density, not colours.
    d.polygon([(0,0),(475,0),(475,610),(0,754)],fill=190)
    d.polygon([(475,0),(720,0),(720,752),(475,610)],fill=218)
    d.polygon([(0,754),(475,610),(720,752),(720,940),(0,940)],fill=152)
    # Light enters from outside the frame, crossing the corner and floor.
    d.polygon([(0,136),(475,280),(475,568),(0,452)],fill=28)
    d.polygon([(475,280),(690,220),(690,487),(475,568)],fill=47)
    d.polygon([(0,754),(475,610),(690,733),(300,940),(0,940)],fill=46)
    # Window mullion shadows, displaced at the fold of the room.
    d.polygon([(0,272),(475,408),(475,432),(0,300)],fill=177)
    d.polygon([(475,408),(690,347),(690,371),(475,432)],fill=202)
    d.polygon([(0,836),(475,685),(500,699),(0,864)],fill=143)
    # An obstruction, barely within the light: a door left ajar.
    d.polygon([(320,0),(376,0),(376,570),(320,589)],fill=201)
    d.polygon([(376,0),(385,0),(385,568),(376,570)],fill=231)
    d.polygon([(320,589),(376,570),(519,691),(463,713)],fill=159)
    # Slight optical softness, still no gradients of ink colour.
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(4.2)),dtype=float)/255
    y,x=np.mgrid[0:H+1,0:W+1]
    a=np.clip(a+0.022*np.sin(x/37+y/63)+0.009*np.cos(x/11-y/17),0,1)
    return 0.18+2.35*a**1.8

def path():
    a=field(); xs=np.arange(0,W+1,3); q=(np.arange(N)+.5)/N
    yy=np.empty((N,len(xs)))
    for j,x in enumerate(xs):
        c=np.concatenate(([0.],np.cumsum((a[:-1,x]+a[1:,x])/2))); c/=c[-1]
        warped=np.interp(q,c,np.arange(H+1))
        # Even return spacing in the margins, independently of the subject.
        t=min(1,x/32,(W-x)/32); t=t*t*(3-2*t)
        yy[:,j]=q*H*(1-t)+warped*t
    assert np.min(np.diff(yy,axis=0))>0
    parts=[]
    for i in range(N):
        seq=range(len(xs)) if i%2==0 else range(len(xs)-1,-1,-1)
        if i==0: parts.append(f'M {xs[0]:.2f} {yy[0,0]:.3f}')
        for j in seq:
            parts.append(f'L {xs[j]:.2f} {yy[i,j]:.3f}')
        if i<N-1:
            j=0 if i%2 else -1; x=xs[j]; a1=yy[i,j]; a2=yy[i+1,j]; r=(a2-a1)/2
            parts.append(f'A {r:.3f} {r:.3f} 0 0 {1 if i%2==0 else 0} {x:.2f} {a2:.3f}')
    return ' '.join(parts)

def svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="267.037mm" viewBox="-45 -45 810 1030" role="img" aria-label="A room crossed by light, drawn with one continuous dark line."><path d="{path()}" fill="none" stroke="#252e30" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/></svg>'''
if __name__=='__main__': Path(__file__).with_name('drawing.svg').write_text(svg(),encoding='utf8')

"""Original deterministic drawing of a floor; no photographic inputs."""
import numpy as np
from PIL import Image
from pathlib import Path
import sys
W,H=1600,1100

def render(seed=2703, treatment=3, return_bounds=False):
    rng=np.random.default_rng(seed)
    Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    def noise(sy,sx):
        # Bilinearly enlarged independent random fields; stable at fixed toolchain.
        gh=max(2,int(H/sy)+2); gw=max(2,int(W/sx)+2)
        a=rng.normal(0,1,(gh,gw)).astype(np.float32)
        return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
    broad=noise(120,135); medium=noise(27,31); fine=noise(3,3)
    warp=noise(170,42)*2.4+noise(70,18)*.8
    thin=noise(95,1.8); coarse=noise(210,5.5)
    c=np.zeros((H,W,3),np.float32)
    bounds=[-31];
    while bounds[-1]<W: bounds.append(bounds[-1]+int(rng.integers(87,147)))
    color=np.array([137,112,86],np.float32)
    for k,(a,b) in enumerate(zip(bounds,bounds[1:])):
        mask=(X>=a)&(X<b); offset=rng.uniform(-19,19); warmth=rng.uniform(-8,10)
        coord=X-a+warp
        # Long lines flow around eccentric knots, rather than a uniform striped texture.
        for _ in range(int(rng.integers(1,4))):
            cx=rng.uniform(a+8,b-8); cy=rng.uniform(-100,H+100)
            dx=X-cx;dy=Y-cy
            coord+=np.sign(dx)*rng.uniform(2.8,7)*np.exp(-(dx/23)**2-(dy/88)**2)
        grain=(np.sin(coord*.83+coarse*.55)*1.7+np.sin(coord*1.64+thin*.38)*1.2+thin*2.1+coarse*4.3)
        local=color+offset+np.array([warmth,0,-warmth*.5]); c[mask]=local+grain[mask,None]
        # staggered butt joints, irregular recessed seam
        joints=[int(rng.integers(-700,100))]
        while joints[-1]<H+700:joints.append(joints[-1]+int(rng.integers(290,680)))
        for j in joints:
            d=Y-j+.45*noise(15,55)
            c-= (mask*np.exp(-abs(d)/.8)*40)[...,None]
            c+= (mask*np.exp(-((d-2)/1.3)**2)*9)[...,None]
            for nx in (a+11,b-12):
                for ny in (j-10,j+11):
                    r=np.sqrt((X-nx)**2+(Y-ny)**2)
                    c-= (np.exp(-(r/2.2)**2)*mask*48)[...,None]
    c+=(broad*4.8+medium*2.8+fine*.95)[...,None]
    # Board gaps retain dark dirt, with a narrow worn lip.
    for a in bounds:
        d=X-a+.5*warp
        c-= (np.exp(-abs(d)/1.15)*45)[...,None]
        c+= (np.exp(-((d-2.4)/1.35)**2)*8)[...,None]
    def rect(cx,cy,w,h,ang,soft=8):
        co=np.cos(ang);si=np.sin(ang);xx=(X-cx)*co+(Y-cy)*si;yy=-(X-cx)*si+(Y-cy)*co
        dist=np.maximum(abs(xx)-w/2,abs(yy)-h/2)+medium*1.5+fine*.4
        return 1/(1+np.exp(np.clip(dist/soft,-50,50))),xx,yy
    # Three distinct generations of finish: the first rug resisted bleaching,
    # a later rug protected only a portion of the old one, then the room was sanded unevenly.
    rug,rx,ry=rect(627,505,792,724,-.017,4.2)
    older,ox,oy=rect(928,622,625,515,.037,9)
    side,sx,sy=rect(1500,360,260,830,.004,3.5)
    c+=rug[...,None]*np.array([25,13,-3])
    c+=older[...,None]*np.array([-25,-19,-14])
    c+=side[...,None]*np.array([-18,-11,2])
    # The two rectangles do not have perfectly visible borders; edges are broken by later abrasion.
    edge=rug*(1-rug)*4
    c-= (edge*(.5+.5*np.clip(medium,-1,1))*5)[...,None]
    # A path worn from one edge to another, passing around the earlier furniture.
    path=np.exp(-((X-(1050+110*np.sin(Y/390)))/118)**2)*(.5+.5*np.clip(1-Y/1600,0,1))
    path+=.55*np.exp(-((Y-(896+36*np.sin(X/300)))/60)**2)*np.exp(-((X-700)/590)**2)
    c+=path[...,None]*np.array([12,14,12])
    c+=(path*noise(8,9)*3)[...,None]
    # The missing table: four compression patches, one dragged several centimetres.
    for cx,cy,a in [(480,333,-.05),(946,329,-.05),(482,737,-.02),(952,731,.10)]:
        scar,lx,ly=rect(cx,cy,38,47,a,1.6)
        halo,_,_=rect(cx,cy,51,58,a,4.0)
        c-=halo[...,None]*np.array([14,16,19])
        c+=scar[...,None]*np.array([27,21,12])
        c-= (np.exp(-((lx+13)/1.1)**2)*np.exp(-(ly/18)**8)*14)[...,None]
        c+=(scar*noise(2,3)*3)[...,None]
    # Fine gouges, mostly parallel to the boards, rendered separately at full resolution.
    overlay=Image.new('L',(W,H),128)
    from PIL import ImageDraw
    draw=ImageDraw.Draw(overlay)
    for i in range(1050):
        x=float(rng.uniform(0,W));y=float(rng.uniform(0,H));length=float(rng.uniform(3,42)**1.05)
        if i<55: x=rng.normal(975,49);y=rng.normal(753,64);length=rng.uniform(18,100)
        angle=rng.normal(np.pi/2,.35) if i>=55 else rng.normal(.23,.16)
        xx=x+length*np.cos(angle); yy=y+length*np.sin(angle)
        shade=int(rng.integers(88,123) if i%3 else rng.integers(133,163))
        draw.line((x,y,xx,yy),fill=shade,width=1 if i%8 else 2)
    c+=(np.asarray(overlay,dtype=np.float32)-128)[...,None]*.55
    # Local pools of darker oxidized finish and damp damage, without decorative splashes.
    stain=np.exp(-(((X-1437)/192)**2+((Y-1007)/105)**2)*1.5)*np.clip(.9+medium*.24+fine*.09,.1,1.4)
    c-=stain[...,None]*np.array([37,31,23])
    for cx,cy,r in [(1208,260,40),(1215,262,47),(302,804,23)]:
        dd=np.sqrt((X-cx)**2+((Y-cy)*1.08)**2)-r+medium*.8
        ring=np.exp(-(dd/1.4)**2)*np.clip(.5+medium*.3,0,1)
        c-=ring[...,None]*np.array([17,19,20])
    # Off-frame daylight. No visible window: the worn surface is the entire composition.
    light=.77+.38*np.exp(-(((X-220)/1050)**2+((Y-70)/850)**2))
    if treatment in (2,3):
        light=.72+.48*np.exp(-(((X-290)/1100)**2+((Y-75)/710)**2))
        # The light band crosses both generations of rug marks; subtle, not a projected graphic.
        d=Y-.25*X-320
        beam=np.exp(-(d/112)**4)*.09
        light+=beam
    if treatment==3:
        # A deliberately flattened exposure: the surface becomes an almost abstract field.
        light=.94+.12*np.exp(-(((X-320)/1200)**2+((Y-100)/900)**2))
        c+=(medium*2+fine*.8)[...,None]
    c*=light[...,None]
    c+=rng.normal(0,.64,(H,W,1)).astype(np.float32)
    img=Image.fromarray(np.uint8(np.clip(c,0,255)), 'RGB')
    return (img,[max(0,min(W,b)) for b in bounds]) if return_bounds else img

def pair():
    original,bounds=render(return_bounds=True)
    # Every board strip is retained exactly. A strip may be cut into two pieces
    # and their order exchanged, but no mark is duplicated or discarded.
    arr=np.array(original)
    strips=[arr[:,a:b] for a,b in zip(bounds,bounds[1:]) if b>a]
    n=len(strips)
    order=np.random.default_rng(1946).permutation(n)
    shifts=np.random.default_rng(1387).integers(140,H-140,n)
    new=np.concatenate([np.roll(strips[i],int(shifts[i]),axis=0) for i in order],axis=1)
    assert new.shape==arr.shape
    return original,Image.fromarray(new),order,shifts,bounds

if __name__=='__main__':
    first,second,*_=pair()
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for name,im in [('first',first),('second',second)]:
        im.save(out/(name+'.jpg'),quality=94,subsampling=0,optimize=False)

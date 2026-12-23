"""Original procedural mark fields. Output deterministic with NumPy 2.3.5."""
from pathlib import Path
import numpy as np, json
P=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(32901)
W,H=550,640
x,y=np.meshgrid(np.arange(W),np.arange(H)); X=x/W; Y=y/H
N=12500
# Layered, irregular contours rather than a photograph or traced source.
def ridge(X, pts, amp=1):
    return np.interp(X,[p[0] for p in pts],[p[1] for p in pts])+amp*(.009*np.sin(X*81)+.006*np.sin(X*151+2)+.003*np.sin(X*419))
def smooth(a,b,v):
    q=np.clip((v-a)/(b-a),0,1);return q*q*(3-2*q)
def field(which):
    if which==0:
        # near bluff from the left; sharp descending promontory
        top=ridge(X,[(0,.24),(.09,.19),(.16,.21),(.24,.16),(.32,.235),(.43,.27),(.50,.34),(.57,.35),(.63,.44),(.69,.49),(.76,.51),(1,.52)])
        foot=ridge(X,[(0,.82),(.14,.78),(.3,.72),(.47,.66),(.61,.61),(.76,.54),(1,.52)],.45)
        rock=(Y>top)&(Y<foot)&(X<.76)
        far=ridge(X,[(0,.45),(.18,.42),(.36,.48),(.58,.465),(.7,.495),(.86,.49),(1,.51)],.28)
        distance=(Y>far)&(Y<.535)
        strata=.5+.5*np.sin((Y+.31*X+.024*np.sin(X*16))*145+2*np.sin(Y*34-X*11))
        grain=.55+.45*np.sin(X*119+Y*73)*np.sin(Y*141-X*51)
        shade=np.clip(.65+.3*np.sin(X*25+Y*7)-.24*np.cos(X*51-Y*18),.15,1)
        w=rock*(.18+.58*strata)*grain*shade+distance*.12*(~rock)
        # ripples past cliff
        water=(Y>.535)&(~rock)
        horizon=.535
    else:
        # distant low island and an almost vertical black sea stack
        top=ridge(X,[(0,.54),(.1,.515),(.21,.48),(.29,.39),(.37,.42),(.45,.365),(.54,.42),(.63,.47),(.73,.49),(.84,.53),(1,.54)],.7)
        foot=ridge(X,[(0,.55),(.18,.57),(.42,.60),(.63,.59),(.82,.56),(1,.55)],.35)
        rock=(Y>top)&(Y<foot)
        stack=(X>ridge(Y,[(0,.76),(.36,.77),(.42,.743),(.49,.73),(.58,.735),(.65,.70),(1,.70)],.30))&(X<ridge(Y,[(0,.81),(.36,.816),(.43,.822),(.48,.804),(.57,.827),(.65,.842),(1,.84)],.30))&(Y>.36+.015*np.sin(X*60))&(Y<.645)
        strata=.5+.5*np.sin((Y-.18*X+.018*np.sin(X*23))*180+1.5*np.sin(X*29+Y*37))
        grain=.6+.4*np.sin(X*119+Y*73)*np.sin(Y*141-X*51)
        w=rock*(.21+.64*strata)*grain+stack*(.42+.42*np.sin(Y*120)**2)
        rock=rock|stack
        water=(Y>.55)&(~rock);horizon=.55
    depth=np.maximum(0,Y-horizon)
    wav=.5+.5*np.cos(40*np.log1p(depth*13)+2.8*np.sin(X*8+depth*13)+.55*np.sin(X*27-depth*11))
    wind=.45+.55*(.5+.5*np.sin(X*20+depth*38))
    w+=water*(.008+.21*wav**6)*wind*(.33+.67*smooth(.02,.35,depth))
    # Negative spaces and a very sparse streaked sky.
    w+=((Y<top)&(Y>.10))*.0008*(.5+.5*np.cos(Y*75+3*np.sin(X*7)))**7
    fade=smooth(0,.025,X)*(1-smooth(.975,1,X))*smooth(.04,.09,Y)*(1-smooth(.91,.99,Y))
    w*=fade
    prob=w.ravel(); ind=rng.choice(W*H,N,p=prob/prob.sum()); yy,xx=np.divmod(ind,W)
    xx=xx+rng.random(N); yy=yy+rng.random(N)
    inside=rock[np.minimum(H-1,yy.astype(int)),np.minimum(W-1,xx.astype(int))]
    # Rock strokes follow diagonal bedding; water strokes follow horizontal swells.
    angle=np.where(inside,(-.29 if which==0 else .20)+.36*np.sin(xx*.026+yy*.013),.075*np.sin(xx*.025+yy*.017)) +rng.normal(0,.075,N)
    length=np.where(inside,4.0+8.0*rng.random(N)**1.5,5+17*rng.random(N)**2)
    thickness=np.where(inside,.58+.76*rng.random(N),.30+.40*rng.random(N))
    # Transfer sequence interleaves dispersed neighbourhoods instead of a raster wipe.
    order=np.argsort((xx/W if which==0 else 1-xx/W)*.7 + rng.random(N)*.65+.10*np.sin(yy*.017))
    return np.column_stack([xx,yy,angle,length,thickness])[order]
a,b=field(0),field(1)
# Rightmost part of source leaves first, leftmost part of destination arrives first.
a=a[::-1]; b=b[::-1]
# Encode original mark geometry with fixed decimal precision.
rows=np.column_stack([a,b,rng.uniform(-1,1,N),rng.uniform(0,1,N)])
(P/'assets'/'marks.json').write_text(json.dumps(np.round(rows,3).tolist(),separators=(',',':')))

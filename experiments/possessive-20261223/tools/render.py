import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from numba import njit
ROOT=Path(__file__).resolve().parents[1]
N=41; W,H=840,560

def model():
    data=json.loads((ROOT/'masks.json').read_text())
    a,b=[np.array([[c=='1' for c in s] for s in data[k]],dtype=bool) for k in ('ours','mine')]
    solid=a[:,:,None]&b[:,None,::-1]
    assert np.array_equal(solid.any(axis=2),a) and np.array_equal(solid.any(axis=1)[:,::-1],b)
    return solid

def mesh(v):
    # Each exposed unit face, with local occlusion from neighbouring material.
    p=np.pad(v,2); ny,nx,nz=v.shape
    faces=[]; colors=[]; normals=[]
    for axis in range(3):
      others=[j for j in range(3) if j!=axis]
      for sign in [-1,1]:
        sl=[slice(2,2+n) for n in v.shape]; sl[axis]=slice(2+sign,2+sign+v.shape[axis])
        coords=np.argwhere(v&~p[tuple(sl)])
        if not len(coords):continue
        oc=np.zeros(len(coords))
        for u,w in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
          c=coords+2; c[:,axis]+=sign; c[:,others[0]]+=u; c[:,others[1]]+=w
          oc+=p[tuple(c.T)]
        for i,c in enumerate(coords):
          poly=[]
          for a,b in [(0,0),(1,0),(1,1),(0,1)]:
            q=c.astype(float);q[axis]+=int(sign>0);q[others[0]]+=a;q[others[1]]+=b
            poly.append([q[1]-nx/2,q[0]-ny/2,q[2]-nz/2])
          faces.append(poly)
        n=np.zeros(3); n[[1,0,2][axis]]=sign
        normals.extend([n]*len(coords))
        # deterministic fired-clay variation, subtly darker in cavities
        seed=(coords[:,0]*729+coords[:,1]*91+coords[:,2]*203+axis*17+sign*5)%97
        colors.extend((.99-.035*oc+.055*(seed/96-.5)).tolist())
    return np.array(faces),np.array(normals),np.array(colors)

@njit(cache=True)
def raster(p,cols,w,h):
    z=np.full((h,w),-1.e9,np.float32); rgb=np.zeros((h,w,3),np.uint8);mask=np.zeros((h,w),np.bool_)
    for f in range(len(p)):
      for k in range(2):
        a=p[f,0];b=p[f,k+1];c=p[f,k+2];den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);
        if abs(den)<1.e-8:continue
        x0=max(0,int(math.floor(min(a[0],b[0],c[0]))));x1=min(w-1,int(math.ceil(max(a[0],b[0],c[0]))));y0=max(0,int(math.floor(min(a[1],b[1],c[1]))));y1=min(h-1,int(math.ceil(max(a[1],b[1],c[1]))))
        for y in range(y0,y1+1):
          for x in range(x0,x1+1):
            u=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/den;v=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/den
            if u>=-1.e-7 and v>=-1.e-7 and u+v<=1.0000001:
              d=u*a[2]+v*b[2]+(1-u-v)*c[2]
              if d>z[y,x]:
                z[y,x]=d;mask[y,x]=True;rgb[y,x]=cols[f]
    return rgb,mask,z

def render(faces,normals,shade,i,ss=2):
    t=i/(N-1); yaw=t*math.pi/2; pitch=math.radians(11)*math.sin(math.pi*t)
    r=np.array([math.cos(yaw),0,-math.sin(yaw)]); forward=np.array([math.sin(yaw),0,math.cos(yaw)])
    up=np.array([0,1,0])*math.cos(pitch)-forward*math.sin(pitch); cam=forward*math.cos(pitch)+np.array([0,1,0])*math.sin(pitch)
    vis=normals@cam>1e-7; f=faces[vis]; ns=normals[vis]
    scale=4.75*ss; w,h=W*ss,H*ss
    p=np.stack([f@r*scale+w/2,-f@up*scale+h*.48,f@cam],axis=-1)
    light=(-.52*r+.72*up+.46*cam); light/=np.linalg.norm(light)
    illumination=.48+.48*np.maximum(ns@light,0)+.08*np.maximum(ns@cam,0)
    color=np.clip(np.array([223.,196.,159.])[None,:]*(illumination*shade[vis])[:,None],0,255).astype(np.uint8)
    rgb,m,z=raster(p,color,w,h)
    yy,xx=np.ogrid[:h,:w]; rad=((xx/w-.5)/.88)**2+((yy/h-.43)/.85)**2
    bg=np.zeros((h,w,3),np.float32)+np.array([31,34,35]); bg+=np.maximum(0,1-rad)[...,None]*np.array([17,15,12]);
    # quiet material noise, anchored in pixel space, no simulated photographic claim
    rng=np.random.default_rng(20261223);noise=rng.normal(0,.75,(h,w,1));bg+=noise
    bg[m]=rgb[m]+noise[m]; out=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).resize((W,H),Image.Resampling.LANCZOS)
    return out

def main():
    dst=Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
    f,n,s=mesh(model()); print('faces',len(f),flush=True)
    ix=list(map(int,sys.argv[2:])) or range(N)
    for i in ix:
      render(f,n,s,i).save(dst/f'{i:02}.jpg',quality=91,subsampling=0,optimize=False)
      print(i,flush=True)
if __name__=='__main__':main()

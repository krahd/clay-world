"""Deterministic offline render using a stylised D2Q9 flow and passive scalar."""
import argparse, base64, subprocess, pathlib
import numpy as np
import cv2
from numba import njit

W,H=256,160
S=3
FPS=20
SECONDS=72
STEPS=4
RELEASE=36
U=.092
TAU=.56
C=np.array([[0,0],[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]])
Q=np.array([4/9,1/9,1/9,1/9,1/9,1/36,1/36,1/36,1/36],np.float32)
OPP=(0,3,4,1,2,7,8,5,6)
Y,X=np.mgrid[:H,:W].astype(np.float32)
DISK=(X-94)**2+(Y-80)**2<18**2
CX=C[:,0,None,None].astype(np.float32);CY=C[:,1,None,None].astype(np.float32)

def equilibrium(r,u,v):
    cu=CX*u+CY*v
    return Q[:,None,None]*r*(1+3*cu+4.5*cu**2-1.5*(u*u+v*v))

@njit(cache=False)
def advance(f,g,u,v,solid,inletv):
    for y in range(H):
        for x in range(W):
            if solid[y,x]:
                u[y,x]=0.;v[y,x]=0.
                for i in range(9):
                    yy=(y+C[i,1])%H;xx=(x+C[i,0])%W
                    g[i,yy,xx]=f[OPP[i],y,x]
                continue
            r=np.float32(0.)
            for i in range(9):r+=f[i,y,x]
            vx=(f[1,y,x]+f[5,y,x]+f[8,y,x]-f[3,y,x]-f[6,y,x]-f[7,y,x])/r
            vy=(f[2,y,x]+f[5,y,x]+f[6,y,x]-f[4,y,x]-f[7,y,x]-f[8,y,x])/r
            if x==0:vx=U;vy=inletv
            u[y,x]=vx;v[y,x]=vy
            vv=1.-1.5*(vx*vx+vy*vy)
            for i in range(9):
                cu=C[i,0]*vx+C[i,1]*vy
                val=f[i,y,x]+(Q[i]*r*(vv+3.*cu+4.5*cu*cu)-f[i,y,x])/TAU
                yy=(y+C[i,1])%H;xx=(x+C[i,0])%W
                g[i,yy,xx]=val
    for i in range(9):
        cu=C[i,0]*U+C[i,1]*inletv
        val=Q[i]*(1.+3.*cu+4.5*cu*cu-1.5*(U*U+inletv*inletv))
        for y in range(H):
            g[i,y,0]=val
            g[i,y,W-1]=g[i,y,W-2]

class Flow:
    def __init__(self):
        self.f=equilibrium(np.ones((H,W),np.float32), np.full((H,W),U,np.float32),np.zeros((H,W),np.float32))
        self.g=np.empty_like(self.f)
        self.u=np.empty((H,W),np.float32);self.v=np.empty_like(self.u)
        self.dye=np.zeros((H,W),np.float32)
        self.n=0
    def step(self,solid):
        inletv=np.float32(.006*np.sin(self.n*.012))
        advance(self.f,self.g,self.u,self.v,solid,inletv)
        self.f,self.g=self.g,self.f
        self.dye=cv2.remap(self.dye,X-self.u,Y-self.v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        ys=Y[:,0]
        bands=(.42+.28*np.sin(ys*.29+.0022*self.n)+.18*np.sin(ys*.65-.0031*self.n)+.10*np.sin(ys*1.17+.001*self.n))
        self.dye[:,0:2]=np.clip((bands*(.45+.55*np.sin(ys*.022+.001*self.n)**2)+.04),0,1)[:,None]
        self.dye[solid]=0
        self.n+=1
        return self.u,self.v

def render(dye,grain):
    d=cv2.resize(dye,(W*S,H*S),interpolation=cv2.INTER_CUBIC).clip(0,1)
    # Silver suspended scalar on a dark field; retain delicate density contrast.
    d=np.clip((d-.06)*1.5,0,1)**.80
    haze=cv2.GaussianBlur(d,(0,0),2.3)
    light=(.78+.22*np.cos(np.linspace(-1.1,1.1,W*S,dtype=np.float32)))[None,:]
    t=np.clip((d*.80+haze*.20)*light+grain*.017,0,1)
    return np.stack([12+174*t,15+184*t,18+181*t],axis=-1).clip(0,255).astype(np.uint8)

def build(out,preview=False):
    cv2.setNumThreads(1);cv2.setUseOptimized(False)
    rng=np.random.default_rng(1515)
    grain=rng.standard_normal((H*S,W*S)).astype(np.float32)
    flow=Flow(); blank=np.zeros_like(DISK)
    for _ in range(3000):flow.step(DISK)
    print("warmup done",flush=True)
    path=pathlib.Path(out)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*S}x{H*S}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-threads','1','-map_metadata','-1','-movflags','+faststart',str(path)]
    proc=None if preview else subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for k in range(FPS*SECONDS):
            solid=DISK if k<RELEASE*FPS else blank
            for _ in range(STEPS):u,v=flow.step(solid)
            if k%(FPS*10)==0 or k==RELEASE*FPS-1:
                assert np.isfinite(flow.f).all() and np.max(np.abs(u))<.5
                if preview:
                    cv2.imwrite(str(path.parent/f'frame-{k:04}.png'),render(flow.dye,grain)[:,:,::-1]); print(k,flush=True)
            if proc:proc.stdin.write(render(flow.dye,grain).tobytes())
            if k%(FPS*10)==0:print("frame",k,flush=True)
    finally:
        if proc:
            proc.stdin.close()
            if proc.wait():raise RuntimeError('ffmpeg failed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('html',type=pathlib.Path);p.add_argument('video',type=pathlib.Path);p.add_argument('--preview',action='store_true');a=p.parse_args()
    build(a.video,a.preview)
    if not a.preview:
        template=pathlib.Path(__file__).with_name('template.html').read_text(encoding='utf-8')
        a.html.write_text(template.replace('@@VIDEO@@',base64.b64encode(a.video.read_bytes()).decode('ascii')),encoding='utf-8')

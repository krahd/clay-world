"""Deterministic analytic relief film. Python 3 + numpy + ffmpeg. No assets."""
import argparse, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).parent
D=84

def smooth(a,b,t):
    x=np.clip((t-a)/(b-a),0,1); return x*x*(3-2*x)

def make_renderer(w,h):
    rng=np.random.default_rng(136)
    Y,X=np.mgrid[0:h,0:w].astype('float32'); X=(X-w*.5)/h; Y=(Y-h*.5)/h
    # irregular, immobile fibres in material coordinates, not a regular lattice
    n=rng.normal(0,1,(h,w)).astype('float32')
    n2=rng.normal(0,1,(h,w)).astype('float32')
    grain=(n+np.roll(n,1,axis=1)+np.roll(n,2,axis=1)+np.roll(n,3,axis=1))*.42+n2*.18
    slow=(np.sin(18*X+4*np.sin(7*Y))*np.cos(15*Y-2*np.sin(6*X)))*.015
    vignette=np.clip(1-.44*((X+.12)**2+(Y-.04)**2),.45,1)
    def g(x,y,sx,sy,angle):
        c=np.cos(angle); s=np.sin(angle); a=c*x+s*y; b=-s*x+c*y
        return np.exp(-.5*((a/sx)**2+(b/sy)**2))
    def frame(t):
        a=smooth(5,25,t)*(1-smooth(53,73,t)); b=smooth(20,42,t)*(1-smooth(58,80,t))
        p=smooth(8,59,t); q=smooth(20,69,t)
        x1=-.57+.79*p; y1=.13-.19*p; x2=.58-.75*q; y2=-.17+.29*q
        # Two distributed loads. Narrow folds form at the encounter, stay after unloading.
        z=.119*a*g(X-x1,Y-y1,.235,.13,-.5)-.034*a*g(X-x1+.12,Y-y1-.10,.19,.08,-.5)
        z+=.106*b*g(X-x2,Y-y2,.20,.14,.48)-.038*b*g(X-x2-.10,Y-y2+.10,.21,.09,.48)
        k=smooth(36,51,t); r=(X-.035)-.56*(Y+.04)+.10*np.sin(5*(Y+.04)); taper=np.exp(-((Y+.035)/.25)**4)
        crease=(.0095*k+.025*a*b)*taper*(np.exp(-((r+.012)/.020)**2)-.76*np.exp(-((r-.017)/.027)**2))
        z+=crease
        # low amplitude stationary nap gives surface relief at grazing incidence
        z+=.00055*np.sin(75*X+3*np.sin(12*Y))*np.cos(58*Y+2*np.sin(11*X))
        dy,dx=np.gradient(z,1/h,1/h); inv=1/np.sqrt(1+dx*dx+dy*dy)
        # light arrives obliquely from upper left; diffuse + grazing sheen
        nd=np.maximum(0,(.83*dx+.49*dy+.22)*inv)
        # directional occlusion by nearby ridges, sampled along incident light
        shade=np.ones_like(z)
        for d in (3,8,17,35):
            sx=max(1,round(d*.85)); sy=max(1,round(d*.52)); zz=np.roll(np.roll(z,sy,0),sx,1)
            occ=np.clip((zz-z-d*.23/h)*h/(d+4)*3,0,.85)
            shade=np.minimum(shade,1-occ)
        sheen=np.maximum(0,(.50*dx+.30*dy+.81)*inv)**14
        # advect microtexture slightly along local displacement, bilinear approximation
        u=X-.063*dx; v=Y-.063*dy
        fiber=(np.sin(430*u+1.7*np.sin(46*v)+.4*np.sin(121*v))*np.sin(150*v+1.5*np.sin(33*u)))*.015
        lum=(.057+.64*nd*shade+.065*sheen)*vignette + slow + fiber + grain*.009
        lum=np.clip(lum,0,1)
        # warm grazing highlight, cool deep nap
        rgb=np.stack((.014+lum*.82,.025+lum*.86,.041+lum*.85),axis=-1)
        return np.uint8(np.clip(rgb*255,0,255))
    return frame

def main():
    p=argparse.ArgumentParser();p.add_argument('--width',type=int,default=640);p.add_argument('--height',type=int,default=400);p.add_argument('--fps',type=int,default=1);p.add_argument('--still',type=float);p.add_argument('--output',default=str(P/'film.mp4'));a=p.parse_args(); render=make_renderer(a.width,a.height)
    if a.still is not None:
        Image.fromarray(render(a.still)).save(a.output);return
    args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.width}x{a.height}','-r',str(a.fps),'-i','-','-an','-vf','framerate=fps=24:interp_start=0:interp_end=255:scene=100','-t',str(D),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',a.output]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        for i in range(D*a.fps+1):proc.stdin.write(render(i/a.fps).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encoding failed')
if __name__=='__main__':main()

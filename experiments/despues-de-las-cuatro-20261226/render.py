"""Original fixed-camera moving image. Python 3, NumPy, SciPy, ffmpeg."""
from pathlib import Path
import sys, subprocess, math
import numpy as np
from scipy.ndimage import gaussian_filter
W,H=800,500
DURATION=64
FPS=3
rng=np.random.default_rng(42)
# All surfaces in metres. The camera is inside an empty room.
cam=np.array([1.72,-3.50,1.48]); target=np.array([-.20,2.50,1.32]); up=np.array([0.,0.,1.])
forward=target-cam; forward/=np.linalg.norm(forward)
right=np.cross(forward,up);right/=np.linalg.norm(right); up=np.cross(right,forward)
x,y=np.meshgrid((np.arange(W)+.5-W/2)/(W/2)*.64,(H/2-np.arange(H)-.5)/(W/2)*.64)
rays=forward+x[...,None]*right+y[...,None]*up
# Nearest positive hit with the enclosing room. 0 back, 1 left, 2 floor, 3 ceiling, 4 right.
planes=[(1,2.5),(0,-3.),(2,0.),(2,3.15),(0,3.)]
dists=np.stack([np.where((d:=((p-cam[a])/rays[...,a]))>0,d,np.inf) for a,p in planes]);face=dists.argmin(0); t=dists.min(0)
X,Y,Z=np.moveaxis(cam+rays*t[...,None],-1,0)
back=face==0; left=face==1; floor=face==2; ceil=face==3; wall=back|left|(face==4)
# Stable multiscale plaster grain, sensor grain and broad tonal irregularity.
def noise(s):
 a=gaussian_filter(rng.standard_normal((H,W)).astype(np.float32),s); return a/(a.std()+1e-8)
n0=noise(.45);n1=noise(2.4);n2=noise(13);n3=noise(48)
tex=.003*n0+.005*n1+.009*n2+.018*n3
base=np.zeros((H,W,3),np.float32)
for mask,col in [(back,[.66,.64,.57]),(left,[.57,.56,.50]),(floor,[.31,.25,.20]),(ceil,[.51,.51,.47]),(face==4,[.62,.59,.53])]:base[mask]=col
base+=tex[...,None]
def smooth(a,b,v):
 q=np.clip((v-a)/(b-a),0,1);return q*q*(3-2*q)
def rect(u,v,x0,x1,y0,y1,soft=.012):
 return smooth(x0-soft,x0+soft,u)*(1-smooth(x1-soft,x1+soft,u))*smooth(y0-soft,y0+soft,v)*(1-smooth(y1-soft,y1+soft,v))
def add(mask, rgb):
 global base
 base+=mask[...,None]*np.array(rgb,dtype=np.float32)
def blend(mask,rgb):
 global base
 base=base*(1-mask[...,None])+mask[...,None]*np.asarray(rgb,np.float32)
# Old paint protected by a wardrobe, two hung pictures and a shelf. No furniture remains.
wardrobe=back*rect(X,Z,-2.57,-.73,.10,2.18,.04)
add(wardrobe,[.09,.08,.055]); add(back*rect(X,Z,-2.63,-2.57,.12,2.18,.025),[-.033,-.032,-.029])
for x0,x1,z0,z1 in [(-.21,.65,1.58,2.24),(1.01,1.48,1.77,2.11)]:
 m=back*rect(X,Z,x0,x1,z0,z1,.017);add(m,[.078,.069,.046]);
 edge=back*(rect(X,Z,x0-.023,x1+.023,z0-.023,z1+.023,.010)-rect(X,Z,x0,x1,z0,z1,.010));add(edge,[-.036,-.029,-.021]);
 # Pin head and small trail under it
 px=(x0+x1)/2; pz=z1+.035
 add(back*np.exp(-((X-px)**2+(Z-pz)**2)/.000035),[-.30,-.28,-.24])
# Lower shelf scar and four old screw holes
add(back*rect(X,Z,-.22,1.57,.95,1.04,.025),[.059,.048,.028])
for xx in [-.15,.37,1.05,1.50]:add(back*np.exp(-((X-xx)**2+(Z-1.015)**2)/.000055),[-.25,-.23,-.19])
# Abraded former skirting, humidity stains, uneven plaster.
damp=wall*np.exp(-Z*5.4)*np.clip(.55+.22*n2+.15*n3,0,1);add(damp,[-.16,-.14,-.09])
# Thin repaired crack from near ceiling down to right of the shelf.
crackx=.84+.10*np.sin(Z*4.2)+.035*np.sin(Z*18)+.015*np.sin(Z*38)
crack=back*np.exp(-((X-crackx)/.0055)**2)*smooth(1.24,1.38,Z)*(1-smooth(2.94,3.10,Z));add(crack,[-.052,-.050,-.039])
# A few pencil marks, formerly a child's height. The strokes stop at different dates.
for i,(zz,ll) in enumerate([(0.84,.10),(.92,.065),(1.03,.14),(1.13,.09),(1.235,.125),(1.29,.06),(1.38,.13)]):
 add(back*rect(X,Z,1.80,1.80+ll,zz,zz+.006,.003)*(.63+.22*(i%3)),[-.23,-.21,-.17])
# A disconnected socket low on the wall.
m=back*rect(X,Z,.46,.59,.23,.32,.004); blend(m,[.48,.46,.40]);
blend(back*rect(X,Z,.466,.584,.24,.313,.003),[.59,.57,.51]);
for xx in [.505,.548]:add(back*np.exp(-((X-xx)**2+(Z-.276)**2)/.000026),[-.38,-.35,-.29])
# Timber skirting and reddish old floor tiles, with irregular grout and a pale protected area.
sk=wall*(1-smooth(.094,.107,Z));blend(sk,[.27,.22,.18]);add(sk*tex,[.30,.25,.21]);add(wall*np.exp(-((Z-.107)/.007)**2),[.055,.046,.036])
# tile joint lines, stable room-space material
fx=np.abs((X+.14)% .38-.19);fy=np.abs((Y+.07)% .38-.19);grout=floor*(1-smooth(.003,.009,np.minimum(fx,fy)))
blend(grout,[.235,.218,.184]); variation=np.sin(np.floor((X+.14)/.38)*55.4+np.floor((Y+.07)/.38)*19.7)*.015;add(floor*variation,[1,.75,.6]);
protected=floor*rect(X,Y,-2.53,-.76,1.62,2.38,.045);add(protected,[.055,.044,.027]);
# Tiny foot marks at edges of the former wardrobe.
for xx in [-2.43,-.89]:
 for yy in [1.72,2.30]:add(floor*np.exp(-((X-xx)**2+(Y-yy)**2)/.002),[-.07,-.05,-.034])
# Window is in the left wall, with a deep reveal and unpainted frame. Exterior is only light.
wy0,wy1=-2.0,.25; wz0,wz1=.91,2.63
reveal=left*rect(Y,Z,wy0-.12,wy1+.12,wz0-.13,wz1+.13,.010);blend(reveal,[.31,.30,.27]);
window=left*rect(Y,Z,wy0,wy1,wz0,wz1,.006);blend(window,[.80,.85,.85]);
frame=window*np.maximum(1-smooth(.028,.048,np.abs(Y-(wy0+wy1)/2)),1-smooth(.024,.042,np.abs(Z-1.83)));blend(frame,[.36,.34,.29]);
# Contact darkness, and exposure rolloff toward edges.
ambient=np.ones((H,W),np.float32)*.39
ambient-=.08*np.exp(-np.abs(X+3)*3)*back+.07*np.exp(-np.abs(Y-2.5)*4)*left+.09*np.exp(-Z*9)*wall
ambient+=.10*np.exp(-((Y+1.4)/2.2)**2)*left+.035*np.exp(-((X+1.4)/2.3)**2)*back
vignette=1-.12*((x/.64)**2+(y/.4)**2)/2
# Rough repair patches at floor level, from a damp wall stripped of paint.
for cx,cz,rx,rz in [(-2.88,.21,.19,.15),(-1.56,.15,.27,.095),(.89,.17,.12,.09),(2.42,.23,.21,.14)]:
 q=((X-cx)/rx)**2+((Z-cz)/rz)**2+.17*n1+.25*n2
 mask=back*(1-smooth(.63,1.15,q));add(mask,[-.10,-.08,-.041]);add(back*np.exp(-((q-1.05)/.11)**2)*.4,[.06,.05,.028])
base=np.clip(base,.025,.95)
# Compute time-dependent illumination by back-projecting the sun ray onto the actual window.
# Finite light source approximated with smooth edge widths; no arbitrary mask animation.
def render(seconds):
 p=seconds/DURATION
 # One continuous, accelerated late-afternoon trajectory. Initially wall, ultimately floor.
 dy=.78+.76*p; dz=-.17-.49*p
 dist=(X+3).clip(0)
 U=Y-dist*dy; V=Z-dist*dz
 softness=.018+.015*dist
 aperture=smooth(wy0,wy0+softness,U)*(1-smooth(wy1-softness,wy1,U))*smooth(wz0,wz0+softness,V)*(1-smooth(wz1-softness,wz1,V))
 mullion=smooth(.028,.028+softness,np.abs(U-(wy0+wy1)/2))*smooth(.024,.024+softness,np.abs(V-1.83))
 direct=aperture*mullion*(back|floor|(face==4))
 # Subtle outside cloud passes; diffuse room stays visible.
 cloud=1-.19*np.exp(-((p-.44)/.057)**2)-.12*np.exp(-((p-.69)/.035)**2)
 sun=cloud*(1-.96*smooth(.76,1.,p))
 incidence=np.where(floor,abs(dz),np.where(back,dy,1.))/(1+dy*dy+dz*dz)**.5
 lit=base*(ambient[...,None]*np.array([.93,1.00,1.10])*(1-.16*p)+direct[...,None]*incidence[...,None]*sun*np.array([1.43,1.16,.83]))
 # sky aperture has its own luminance, without clipped white
 lit=lit*(1-window[...,None])+window[...,None]*base*(.76-.25*p)
 out=np.clip(lit,0,1)**(1/2.2)
 out*=vignette[...,None];out+=.003*n0[...,None]
 return np.ascontiguousarray(np.uint8(np.clip(out,0,1)*255))

def main():
 out=Path(sys.argv[1]);out.parent.mkdir(parents=True,exist_ok=True)
 if out.suffix=='.png':
  from PIL import Image
  Image.fromarray(render(float(sys.argv[2]))).save(out);return
 command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-vf','tpad=stop_mode=clone:stop_duration=1,minterpolate=fps=12:mi_mode=blend,trim=duration=64','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-threads','2',str(out)]
 proc=subprocess.Popen(command,stdin=subprocess.PIPE)
 for i in range(DURATION*FPS):proc.stdin.write(render(i/FPS).tobytes())
 proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':main()

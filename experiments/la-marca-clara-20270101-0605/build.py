"""Render La marca clara, original procedural moving image. No external assets."""
import base64, subprocess, pathlib
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
W,H,FPS,DURATION = 480,320,24,42
rng = np.random.default_rng(6112027)
y,x = np.mgrid[:H,:W].astype(np.float32)*2
def noise(scale):
    a=rng.standard_normal((H,W)).astype(np.float32)
    a=gaussian_filter(a,max(.15,scale/2))
    return a / max(a.std(),0.001)
def smooth(z):
    z=np.clip(z,0,1)
    return z*z*(3-2*z)
def box(x,y,l,t,r,b,edge):
    return smooth((x-l)/edge+.5)*smooth((r-x)/edge+.5)*smooth((y-t)/edge+.5)*smooth((b-y)/edge+.5)
# Flat, hand-finished plaster. The material and its old trace never animate.
low=noise(36); mid=noise(8); fine=noise(.8); grain=noise(.25)
wall = (0.014*low + .005*mid + .0045*fine + .002*grain
        + .022*(1-y/640) - .026*(x/960))
# Slightly irregular fading at the edges of an old picture, with a retained nail.
dx = 1.1*np.sin(y*.057)+.7*np.sin(y*.139)
dy = .9*np.sin(x*.049)
trace=box(x+dx,y+dy,324,146,648,468,4.5)
wall+=trace*(.041+.004*mid)
# A barely darker strip below the frame: dust that collected beneath it.
wall-=.009*box(x,y,321,469,652,476,5)
# Small nail hole, not an icon or marker.
r=np.hypot(x-486,y-138)
wall-= .16*np.exp(-r*r/2.5)
wall+= .024*np.exp(-((x-487.5)**2+(y-139.7)**2)/5)
# Left edge of a painted wooden skirting board, seen almost straight on.
board=smooth((y-574)/2+.5)
base=np.stack([.58+wall,.545+wall,.477+wall],-1)
base = base*(1-board[...,None]) + np.stack([.462+wall,.445+wall,.402+wall],-1)*board[...,None]
base -= (.028*np.exp(-((y-577)/1.3)**2))[...,None]
base += (.018*np.exp(-((y-581)/2.6)**2))[...,None]
# A window outside the frame, projected at an oblique angle. Illumination
# is an independent geometry; the picture's rectangle is not a mask for it.
# Time is compressed, continuous, with no camera motion or cuts.
def frame(t):
    p=t/DURATION
    u=x-(104+440*p)-.18*(y-320)
    v=y-(68+24*p)+.055*(x-480)
    lit=box(u,v,0,0,330,415,14)
    bars=1-.94*box(u,v,155,0,169,415,11)
    bars*=1-.94*box(u,v,0,178,330,190,11)
    # Cloud passing, a slight uneven attenuation, not a separate event.
    strength=.265*(1-.32*np.exp(-((p-.64)/.105)**2))
    illum=lit*bars*strength
    a=base+illum[...,None]*np.array([1,.91,.71],np.float32)
    # The light also falls on the skirting; the local reflectance persists.
    a-=illum[...,None]*board[...,None]*.17
    return np.uint8(np.clip(a,0,1)*255+.5)

def main():
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-vf','scale=960:640:flags=bicubic','-c:v','libx264','-threads','2','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'film.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(FPS*DURATION):
        proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close()
    if proc.wait(): raise RuntimeError('ffmpeg failed')
    # Extract a real decoded film frame rather than simulate a screenshot.
    subprocess.run(['ffmpeg','-y','-v','error','-ss','18','-i',str(ROOT/'film.mp4'),'-frames:v','1',str(ROOT/'still.png')],check=True)
    vid=base64.b64encode((ROOT/'film.mp4').read_bytes()).decode('ascii')
    html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La marca clara</title><style>*{box-sizing:border-box}body{margin:0;background:#161614;color:#d5d0c6;font:14px system-ui,sans-serif;min-height:100svh;display:grid;place-items:center}main{width:min(100%,1000px);padding:clamp(10px,3vw,32px)}video{width:100%;display:block;background:#171715;max-height:84svh}footer{display:flex;justify-content:space-between;margin-top:12px;gap:12px;letter-spacing:.04em}a{color:inherit}small{color:#b0aaa0}</style><main><video controls playsinline preload="metadata" aria-label="La marca clara. Película muda de 42 segundos."><source src="data:video/mp4;base64,'''+vid+'''" type="video/mp4"></video><footer><span>La marca clara</span><small>0:42 · sin sonido</small></footer></main></html>'''
    (ROOT/'preview.html').write_text(html,encoding='utf-8')
if __name__=='__main__': main()

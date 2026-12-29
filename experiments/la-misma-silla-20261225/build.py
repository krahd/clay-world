#!/usr/bin/env python3
"""La misma silla: exact orthogonal intersection of two hand-drawn silhouettes."""
import sys, math, struct, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
W,H=72,96

def silhouettes():
    a=Image.new('1',(W,H)); b=Image.new('1',(W,H)); d=ImageDraw.Draw(a); e=ImageDraw.Draw(b)
    # Empty chair, front elevation: rounded high back, slim uprights, seat, feet.
    d.rounded_rectangle((16,4,55,51),radius=6,fill=1)
    d.rectangle((17,46,21,60),fill=1); d.rectangle((50,46,54,60),fill=1)
    d.rounded_rectangle((11,57,60,63),radius=2,fill=1)
    d.polygon([(15,62),(21,62),(19,91),(13,91)],fill=1)
    d.polygon([(50,62),(56,62),(58,91),(52,91)],fill=1)
    # Occupied chair, side elevation. The profile is deliberately not portraiture.
    e.polygon([(15,22),(19,21),(24,57),(46,57),(46,63),(23,63),(19,91),(14,91),(17,60)],fill=1)
    e.polygon([(40,61),(46,61),(49,91),(44,91)],fill=1)
    # Figure: head (with nose), nape, shoulders, leaning torso, thigh and calf.
    e.polygon([(32,4),(39,4),(44,7),(46,13),(46,17),(49,20),(46,22),(46,26),(42,28),(38,27),(37,31),(31,31),(31,25),(27,21),(26,14),(28,8)],fill=1)
    e.polygon([(30,26),(39,28),(43,38),(43,45),(39,52),(45,54),(53,55),(57,60),(56,68),(52,83),(53,86),(62,87),(64,91),(45,91),(44,86),(47,66),(32,64),(23,61),(22,53),(25,43),(26,34)],fill=1)
    # Forearm in lap; separated from chest by a small triangular opening.
    e.polygon([(36,33),(40,36),(44,47),(52,47),(55,49),(54,52),(42,53),(35,43)],fill=1)
    A=np.asarray(a,dtype=bool); B=np.asarray(b,dtype=bool)
    return A,B

def make_volume():
    A,B=silhouettes()
    # Array order z (top down), y (side image horizontal), x (front image horizontal).
    v=A[:,None,:] & B[:,:,None]
    assert np.array_equal(v.any(axis=1),A) and np.array_equal(v.any(axis=2),B)
    return v,A,B

# The six exposed voxel faces. Vertex orders give outward winding in world x,y,z-up.
# Geometry coordinates are grid edges, not sample centres.
DIRS=[(0,0,-1), (0,0,1), (0,-1,0), (0,1,0), (-1,0,0), (1,0,0)]

def surfaces(v):
    p=np.pad(v,1)
    for dz,dy,dx in DIRS:
        n=p[1+dz:1+dz+v.shape[0],1+dy:1+dy+v.shape[1],1+dx:1+dx+v.shape[2]]
        for z,y,x in np.argwhere(v & ~n):
            X,Y,Z=int(x),int(y),H-int(z)-1
            if dx==-1: q=[(X,Y,Z),(X,Y,Z+1),(X,Y+1,Z+1),(X,Y+1,Z)]
            elif dx==1: q=[(X+1,Y,Z),(X+1,Y+1,Z),(X+1,Y+1,Z+1),(X+1,Y,Z+1)]
            elif dy==-1: q=[(X,Y,Z),(X+1,Y,Z),(X+1,Y,Z+1),(X,Y,Z+1)]
            elif dy==1: q=[(X,Y+1,Z),(X,Y+1,Z+1),(X+1,Y+1,Z+1),(X+1,Y+1,Z)]
            elif dz==-1: q=[(X,Y,Z+1),(X+1,Y,Z+1),(X+1,Y+1,Z+1),(X,Y+1,Z+1)]
            else: q=[(X,Y,Z),(X,Y+1,Z),(X+1,Y+1,Z),(X+1,Y,Z)]
            yield (dx,dy,-dz),q

def make_stl(faces,path):
    # 1.8 mm per cell. No printer supports or claims of printability.
    with path.open('wb') as f:
        f.write(b'La misma silla | cell pitch 1.8 mm'.ljust(80,b'\0')); f.write(struct.pack('<I',len(faces)*2))
        for n,q in faces:
            for inds in ((0,1,2),(0,2,3)):
                f.write(struct.pack('<12fH',*n,*[1.8*c for i in inds for c in q[i]],0))

from numba import njit

@njit(cache=False)
def raycast(v,angle,tilt,size):
    # Orthographic ray casting with exact grid traversal, not a depth-sorted drawing.
    a=angle*math.pi/180; t=tilt*math.pi/180
    right=np.array([math.cos(a),math.sin(a),0.])
    up=np.array([-math.sin(a)*math.sin(t),math.cos(a)*math.sin(t),math.cos(t)])
    direction=np.array([-math.sin(a)*math.cos(t),math.cos(a)*math.cos(t),-math.sin(t)])
    for j in range(3):
        if abs(direction[j])<1e-10:direction[j]=0.
    dims=np.array([W,W,H]); center=np.array([W/2,W/2,H/2]); image=np.zeros((size,size,4),np.uint8)
    light=np.array([-.45,-.85,.72]);light/=np.sqrt((light*light).sum())
    bounce=np.array([.8,-.4,-.2]);bounce/=np.sqrt((bounce*bounce).sum())
    # normal in camera coordinates for stable illumination as the piece turns
    for row in range(size):
        for col in range(size):
            u=(col+.5-size/2)*112/size; h=(size/2-row-.5)*112/size
            o=center+right*u+up*h-direction*150
            low=0.;high=300.;entry=-1;valid=True
            for j in range(3):
                if direction[j]==0:
                    if o[j]<0 or o[j]>=dims[j]:valid=False;break
                else:
                    ta=-o[j]/direction[j];tb=(dims[j]-o[j])/direction[j]
                    if min(ta,tb)>low:low=min(ta,tb);entry=j
                    high=min(high,max(ta,tb))
            if not valid or low>=high:continue
            p=o+direction*(low+1e-7);cell=np.floor(p).astype(np.int64);step=np.zeros(3,np.int64);nextt=np.full(3,1e12);delta=np.full(3,1e12)
            for j in range(3):
                if direction[j]!=0:
                    step[j]=1 if direction[j]>0 else -1
                    nextt[j]=(cell[j]+(1 if step[j]>0 else 0)-o[j])/direction[j]
                    delta[j]=abs(1/direction[j])
            for _ in range(250):
                if cell[0]<0 or cell[0]>=W or cell[1]<0 or cell[1]>=W or cell[2]<0 or cell[2]>=H:break
                x,y,z=cell
                if v[H-1-z,y,x]:
                    n=np.zeros(3);n[entry]=-step[entry]
                    nc=np.array([(n*right).sum(),(n*direction).sum(),(n*up).sum()]); lit=max(0.,(nc*light).sum());ref=max(0.,(nc*bounce).sum())
                    grain=((x*13+y*37+z*73)%17-8)*.55
                    factor=.68+.52*lit+.10*ref
                    image[row,col,0]=min(255,max(0,132*factor+grain));image[row,col,1]=min(255,max(0,91*factor+grain));image[row,col,2]=min(255,max(0,68*factor+grain));image[row,col,3]=255;break
                j=np.argmin(nextt)
                if nextt[j]>high:break
                cell[j]+=step[j];nextt[j]+=delta[j];entry=j
    return image

def render_frames(v):
    import io,base64
    result=[]
    for t in (0,19.5):
        frames=[]
        for a in range(0,91,3):
            pixels=raycast(v,a,t,480)
            im=Image.fromarray(pixels,'RGBA');buf=io.BytesIO();im.save(buf,format='PNG',compress_level=9)
            frames.append('data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
        result.append(frames)
    return result

HTML='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La misma silla</title><style>
:root{color-scheme:light;--paper:#e9e5da;--ink:#292620;--soft:#726b5d}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Georgia,"Times New Roman",serif}main{max-width:920px;margin:auto;padding:clamp(18px,4vw,54px) clamp(18px,5vw,64px) 28px}header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #a9a093;padding-bottom:14px}h1{font-size:clamp(23px,4vw,35px);font-weight:normal;letter-spacing:-.035em;margin:0}header span,footer,.controls{font-family:system-ui,sans-serif;font-size:12px;color:var(--soft);letter-spacing:.035em}.stage{position:relative;margin:16px 0 12px;aspect-ratio:1.24;background:radial-gradient(ellipse at 50% 42%,#f7f4eb,#ded9cd);overflow:hidden}canvas{width:100%;height:100%;display:block;touch-action:pan-y}#fallback{position:absolute;inset:0;width:100%;height:100%;display:none}.stage.failed #fallback{display:block}.stage.failed canvas{display:none}.controls{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center}.controls button,.options button{font:inherit;color:var(--ink);background:none;border:1px solid #afa798;border-radius:0;padding:9px 12px;cursor:pointer}.controls button:hover,.options button:hover{background:#d9d3c4}input{width:100%;accent-color:#655747;min-width:0}.options{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-top:12px;font:12px system-ui,sans-serif;color:var(--soft)}footer{border-top:1px solid #a9a093;margin-top:30px;padding-top:13px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}footer a{color:inherit;text-underline-offset:3px}#angle{font-variant-numeric:tabular-nums;min-width:42px;text-align:right}button:focus-visible,input:focus-visible{outline:2px solid #594235;outline-offset:3px}.failed~.options{display:none}@media(max-width:480px){.stage{aspect-ratio:.94}.controls{gap:7px}.controls button{padding:9px 8px}header span{font-size:10px}footer{margin-top:20px}}</style></head><body><main><header><h1>La misma silla</h1><span>Una pieza · dos vistas</span></header><div class="stage" id="stage"><img id="view" alt="Escultura: de frente una silla vacía, de perfil una persona sentada" draggable="false"></div><div class="controls"><button id="front" aria-label="Vista frontal">Frente</button><input id="rotation" aria-label="Ángulo de giro" type="range" min="0" max="90" step="3" value="0"><button id="side" aria-label="Vista lateral">Perfil</button></div><div class="options"><div><button id="light" aria-pressed="false">Sombra</button> <button id="tilt" aria-pressed="false">Desde arriba</button></div><span id="angle">0°</span></div><footer><span>25.12.2026</span><a id="model" href="__STL__" download="la-misma-silla.stl">Modelo de la pieza (STL)</a></footer></main><style>#view{width:100%;height:100%;display:block;object-fit:contain;touch-action:pan-y;user-select:none;cursor:ew-resize}#view.shadow{filter:brightness(0) opacity(.82)}</style><script>
const frames=__FRAMES__,view=document.querySelector('#view'),slider=document.querySelector('#rotation'),angle=document.querySelector('#angle');let shade=false,tilt=false,serial=0;
function draw(){let a=Number(slider.value);angle.textContent=a+'°';view.src=frames[tilt?1:0][Math.round(a/3)];view.classList.toggle('shadow',shade)}
function set(a){slider.value=Math.round(Math.max(0,Math.min(90,a))/3)*3;draw()}slider.addEventListener('input',draw);document.querySelector('#front').onclick=()=>set(0);document.querySelector('#side').onclick=()=>set(90);document.querySelector('#light').onclick=e=>{shade=!shade;e.currentTarget.setAttribute('aria-pressed',String(shade));draw()};document.querySelector('#tilt').onclick=e=>{tilt=!tilt;e.currentTarget.setAttribute('aria-pressed',String(tilt));draw()};let drag=null;view.addEventListener('pointerdown',e=>{drag={x:e.clientX,a:Number(slider.value)};view.setPointerCapture(e.pointerId)});view.addEventListener('pointermove',e=>{if(drag)set(drag.a+(e.clientX-drag.x)*.35)});for(let name of ['pointerup','pointercancel','lostpointercapture'])view.addEventListener(name,()=>drag=null);draw();window.artwork={get ready(){return view.complete&&view.naturalWidth>0},get angle(){return Number(slider.value)},get frames(){return frames.map(x=>x.length)}};
</script></body></html>'''

def main(output):
    import base64
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    v,A,B=make_volume(); faces=list(surfaces(v)); stl=output.with_suffix('.stl');make_stl(faces,stl)
    html=HTML.replace('__FRAMES__',json.dumps(render_frames(v),separators=(',',':'))).replace('__STL__','data:application/octet-stream;base64,'+base64.b64encode(stl.read_bytes()).decode())
    output.write_text(html,encoding='utf-8')
    print(json.dumps({'voxels':int(v.sum()),'faces':len(faces),'triangles':len(faces)*2,'front_pixels':int(A.sum()),'side_pixels':int(B.sum())}))
if __name__=='__main__': main(sys.argv[1])

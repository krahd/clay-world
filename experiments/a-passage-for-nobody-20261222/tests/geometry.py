from pathlib import Path
import sys,math,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import rawscene,field,scene,path
root=Path(__file__).resolve().parents[1]
# The camera station path must lie in air, including between samples.
g=field();zs=np.linspace(-19,20,401)
clear=[float(scene(g,path(float(z)),-.92+.13*math.sin(z*.33),float(z))) for z in zs]
assert min(clear)>.05,min(clear)
# Three vertical apertures each intersect the corridor and emerge at the roof.
# Sample the exact field used by the renderer, not a proxy image.
openings=[]
for z in [-6.5,0,6.5]:
    # centre line of tapered slit: v=0 corrected for shear and angle.
    i=round((z+6.5)/6.5); angle=(-.47 if i==1 else .36)+.10*i
    vals=[]
    for y in np.linspace(.4,4.5,101):
        v=-.17*(y-2)*(1 if i!=1 else -1); x=path(z)-v*math.sin(angle); zz=z+v*math.cos(angle)
        vals.append(float(scene(g,x,y,zz)))
    assert min(vals)>0.,(z,min(vals));openings.append(min(vals))
frames=sorted((root/'src/frames').glob('*.jpg'));assert len(frames)==97
for f in frames:
    with Image.open(f) as im: assert im.size==(1160,650);im.verify()
print(json.dumps({'camera_samples':len(clear),'minimum_positive_field':min(clear),'slit_minimum_positive_field':openings,'frames':len(frames)},indent=2))

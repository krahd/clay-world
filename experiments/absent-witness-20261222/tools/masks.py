from pathlib import Path
import math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from parent_render import fields,projection,NX,NY
root=Path(__file__).resolve().parents[1]
a,b=fields(); N=90
# Both channels sampled from the same original implicit volume. Invert vertical model coordinates for display.
for axis in (0,1):
 atlas=np.zeros((NY*9,NX*10),np.uint8)
 for i in range(N):
  ang=2*math.pi*i/N
  m=gaussian_filter(projection(a,b,math.cos(ang),math.sin(ang),axis),1.1)
  y,x=divmod(i,10);atlas[y*NY:(y+1)*NY,x*NX:(x+1)*NX]=np.flipud(np.clip(m*255,0,255).astype(np.uint8))
 im=Image.new("RGBA",(NX*10,NY*9),(39,34,31,255)); im.putalpha(Image.fromarray(atlas)); im.save(root/"assets"/f"axis{axis}.png",optimize=True)
 print('axis',axis,flush=True)

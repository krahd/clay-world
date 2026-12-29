"""Export a closed, interpolated surface of the voxel solid as OBJ (metres).
The render and exact projection checks still use the original voxel occupancy.
"""
from render import V, lo, cell, root
import numpy as np
from skimage.measure import marching_cubes
v,f,_,_=marching_cubes(np.pad(V.astype(np.float32),1),.5,allow_degenerate=False)
v=(v-.5)*cell+lo
# Orient triangles outward (positive signed volume).
signed=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
if signed<0:f=f[:,::-1]
with (root/'sculpture.obj').open('w') as out:
    out.write('# El mismo volumen: dos luces; metres; interpolated voxel surface\n')
    for x,y,z in v:out.write(f'v {x:.6f} {y:.6f} {z:.6f}\n')
    for a,b,c in f+1:out.write(f'f {a} {b} {c}\n')
print(len(v),'vertices;',len(f),'triangles')

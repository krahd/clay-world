from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage.measure import marching_cubes
import trimesh, json, base64

N=96
# Orthographic profiles: x horizontal, y from the top. z horizontal in other profile.
def profile(kind):
    im=Image.new('1',(N,N)); d=ImageDraw.Draw(im)
    if kind=='chair':
        # slightly inclined back, seat, two legs and stretchers
        d.polygon([(20,8),(28,8),(33,51),(74,51),(74,59),(31,59),(26,90),(19,90),(23,57)],fill=1)
        d.polygon([(65,56),(73,56),(78,90),(70,90)],fill=1)
        d.polygon([(24,75),(73,75),(74,79),(23,79)],fill=1)
    else:
        # A seated figure: head, neck, curved torso, forearms, folded legs.
        d.ellipse((36,8,57,30),fill=1)
        d.polygon([(41,25),(54,25),(56,33),(64,38),(66,49),(63,57),(58,64),(37,64),(31,57),(29,44),(32,36),(41,31)],fill=1)
        d.polygon([(31,39),(36,42),(36,54),(46,60),(43,65),(29,60),(25,52)],fill=1)
        d.polygon([(62,40),(67,44),(70,56),(64,63),(53,66),(51,61),(62,56)],fill=1)
        d.polygon([(34,59),(48,60),(47,75),(43,85),(44,90),(24,90),(23,86),(32,82)],fill=1)
        d.polygon([(49,59),(62,59),(66,82),(75,86),(74,90),(54,90),(54,84)],fill=1)
    return np.asarray(im,dtype=bool)
a,b=profile('chair'),profile('person')
assert np.array_equal(a.any(1), b.any(1))
# Coordinates y,x,z. Full intersection of two independently drawn visual hulls.
vol=a[:,:,None]&b[:,None,:]
assert np.array_equal(vol.any(2),a) and np.array_equal(vol.any(1),b)
labels,n=ndimage.label(vol); assert n==1,n
# Sub-voxel iso-surface, closed and connected.
verts,faces,_,_=marching_cubes(np.pad(vol,1).astype(np.float32),0.5,allow_degenerate=False)
# physical units in mm. Y upright in viewer, z maps to person horizontal at +90 degrees.
verts=verts[:,[1,0,2]]-1
verts[:,1]=N-1-verts[:,1]
verts-=np.array([47.5,47.5,47.5]); verts*=1.7
mesh=trimesh.Trimesh(vertices=verts,faces=faces,process=False)
mesh.fix_normals(); assert mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1
out=Path(__file__).parent
# STL has Z upright for slicing; do not imply printability without physical tests.
physical=mesh.copy(); physical.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); physical.apply_translation([0,0,-physical.bounds[0,2]])
physical.export(out/'object.stl')
def enc(x,dtype):return base64.b64encode(np.asarray(x,dtype=dtype).tobytes()).decode('ascii')
assert len(mesh.vertices)<65536
payload={'p':enc(mesh.vertices/90,'<f4'),'n':enc(mesh.vertex_normals,'<f4'),'f':enc(mesh.faces,'<u2')}
(out/'index.html').write_text((out/'viewer.html.in').read_text().replace('__MESH__',json.dumps(payload,separators=(',',':'))),encoding='utf-8')
print(json.dumps({'vertices':len(mesh.vertices),'faces':len(mesh.faces),'watertight':mesh.is_watertight,'volume_mm3':mesh.volume,'bounds_mm':physical.extents.tolist(),'voxel_components':n,'projection_pixels':[int(a.sum()),int(b.sum())]}))

"""Finite-source laminated sculpture study. Geometry in full-size equivalent metres;
physical model at 1:10. Ideal point lights, independently illuminated wall planes.
No claim of structural feasibility or physical fabrication."""
from pathlib import Path
import numpy as np
from scipy.ndimage import label, binary_dilation
from scipy.spatial import ConvexHull
from PIL import Image
from numba import njit,prange
from render import V,lo,cell,hit_voxel
import json,sys
root=Path(__file__).resolve().parent
L=4.; height=.05; wall=-2.05
lights=np.array([[L,height,0.],[0.,height,L]])
x,y,z=np.meshgrid(*(lo[i]+(np.arange(V.shape[i])+.5)*cell for i in range(3)),indexing='ij',sparse=True)
def lookup(mask,u,v,axis):
    i=np.floor((u-lo[axis])/cell).astype(int);j=np.floor((v-lo[1])/cell).astype(int)
    return (i>=0)&(i<128)&(j>=0)&(j<128)&mask[np.clip(i,0,127),np.clip(j,0,127)]
fz=(L-wall)/(L-z);fx=(L-wall)/(L-x)
C=np.ascontiguousarray(lookup(V.any(axis=2),x*fz,height+(y-height)*fz,0)&lookup(V.any(axis=0).T,z*fx,height+(y-height)*fx,2))
# Quantise conservatively in 4.2 mm physical sheets (2 voxels at 1:10).
# Intersection retains narrow light passages better than union.
floor=int(round(-lo[1]/cell)); top=int(np.argwhere(C)[:,1].max()); M=np.zeros_like(C)
for j in range(floor,top+1,2):
    mask=C[:,j:j+2,:].all(axis=1);M[:,j:j+2,:]=mask[:,None,:]
# Add narrow feet below earliest supported layer, only in that footprint.
bottom=int(np.argwhere(M)[:,1].min());M[:,floor:bottom,:]=M[:,bottom:bottom+1,:]
# Attach the isolated one-cell island on layer 15 to the preceding layer.
M[82:84,36:38,77]=True
# Broaden the two floor contacts by two lattice cells, not a visible plinth.
M[:,floor:floor+2,:]=binary_dilation(M[:,floor,:],iterations=2)[:,None,:]
M=np.ascontiguousarray(M)
W,H=320,300; pitch=.015
@njit(parallel=True)
def project(vol,axis,point):
    im=np.zeros((H,W),np.uint8)
    for j in prange(H):
        for i in range(W):
            u=wall+(i+.5)*pitch;v=(j+.5)*pitch
            q=np.array([u,v,wall]) if axis==2 else np.array([wall,v,u])
            o=np.array([0.,height,L]) if axis==2 else np.array([L,height,0.])
            if not point:o=q.copy();o[axis]=5.
            t,_,_=hit_voxel(o,q-o,vol,lo,cell);im[j,i]=t<1.
    return im
@njit
def shade(o,d,vol):
    ts=np.array([(wall-o[0])/d[0],-o[1]/d[1],(wall-o[2])/d[2]])
    k=np.argmin(ts);tw=ts[k];p=o+tw*d
    t,f,sgn=hit_voxel(o,d,vol,lo,cell)
    if t<tw:
        q=o+t*d;n=np.zeros(3);n[f]=sgn
        illum=.18+.27*max(0.,n[1]);
        for j in range(2):
            delta=lights[j]-q;norm=np.sqrt((delta*delta).sum());dot=(n*delta).sum()/norm
            if dot>0:
                a,_,_=hit_voxel(q+n*1e-6,delta,vol,lo,cell)
                illum+=.42*dot*(1. if a>1. else .05)
        # Distinct laminated sheets, not applied texture hiding geometry.
        band=((q[1]-lo[1])/cell-floor)%2
        tint=.83 if band<.11 or band>1.89 else 1.
        return np.array([.43,.29,.16])*illum*tint
    if k==0 or k==2:
        # Isolated wall fields: assumes baffles that prevent cross illumination.
        delta=lights[0 if k==0 else 1]-p
        a,_,_=hit_voxel(p+delta*1e-6,delta,vol,lo,cell)
        light=.23 if a<1. else .94
        return np.array([.91,.9,.86])*light
    light=.58
    for j in range(2):
        delta=lights[j]-p;a,_,_=hit_voxel(p+delta*1e-6,delta,vol,lo,cell)
        light+=.09 if a>1. else 0.
    return np.array([.76,.72,.66])*light
@njit(parallel=True)
def picture(w,h,vol):
    d=np.array([-.72,-.33,-.69]);d/=np.sqrt((d*d).sum());right=np.cross(d,np.array([0.,1.,0.]));right/=np.sqrt((right*right).sum());up=np.cross(right,d)
    center=np.array([-.55,.98,-.55]);out=np.zeros((h,w,3),np.uint8)
    for j in prange(h):
        for i in range(w):
            o=center+right*((i+.5-w/2)*4.12/h)+up*((h/2-j-.5)*4.12/h)-d*12
            rgb=shade(o,d,vol)
            for k in range(3):out[j,i,k]=int(255*min(1.,max(0.,rgb[k]))**(1/2.2))
    return out

def svg_path(mask):
    # Oriented unit square edges, cancel shared boundaries, evenodd fill.
    # Individual runs are rectangles, but output is actual closed contour paths.
    edges=set()
    for i,j in np.argwhere(mask):
        a,b,c,d=(int(i),int(j)),(int(i+1),int(j)),(int(i+1),int(j+1)),(int(i),int(j+1))
        for e in [(a,b),(b,c),(c,d),(d,a)]:
            if (e[1],e[0]) in edges:edges.remove((e[1],e[0]))
            else:edges.add(e)
    out=[]
    while edges:
        a,b=min(edges);edges.remove((a,b));pts=[a,b]
        while b!=a:
            opts=[e for e in edges if e[0]==b]
            if not opts:raise RuntimeError('open contour')
            # Prefer left turn at diagonal contacts to trace one piece.
            dx,dy=b[0]-pts[-2][0],b[1]-pts[-2][1]
            e=max(opts,key=lambda e:(dx*(e[1][1]-b[1])-dy*(e[1][0]-b[0]),e[1]))
            edges.remove(e);b=e[1];pts.append(b)
        out.append('M'+' L'.join(f'{i},{j}' for i,j in pts[:-1])+' Z')
    return ' '.join(out)
if __name__=='__main__':
    refs=[project(V,a,False) for a in (2,0)];ims=[project(M,a,True) for a in (2,0)]
    scores=[float(np.count_nonzero(a&b)/np.count_nonzero(a|b)) for a,b in zip(refs,ims)]
    # Check individual sheet components and whether each meets the prior sheet.
    layers=[];prev=None;out=root/'layers';out.mkdir(exist_ok=True)
    for j in range(floor,top+1,2):
        mask=M[:,j,:]
        if not mask.any():continue
        labels,n=label(mask);unsupported=0 if prev is None else sum(not np.any(prev&(labels==i)) for i in range(1,n+1))
        path=svg_path(mask);idx=len(layers)+1
        # 128 lattice units * 2.1 mm per unit at scale 1:10. SVG exact 1:1 physical size.
        (out/f'{idx:02d}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="268.8mm" height="268.8mm" viewBox="0 0 128 128"><path d="{path}" fill="black" fill-rule="evenodd"/></svg>\n')
        layers.append(dict(layer=idx,voxel_y=j,components=int(n),unsupported_from_below=int(unsupported),cells=int(mask.sum())));prev=mask
    contact=np.argwhere(M[:,floor,:]); hull=ConvexHull(contact); com=np.argwhere(M).mean(0)[[0,2]]
    margin=float(-max(hull.equations[:,:2]@com+hull.equations[:,2])*2.1)
    info=dict(ideal_uniform_density_com_margin_mm=margin,scale='1:10',sheet_mm=4.2,cell_mm=2.1,wall_offset_mm=205,light_offset_mm=400,light_height_mm=5,volume_voxels=int(M.sum()),components=int(label(M)[1]),floor_cells=int(M[:,floor,:].sum()),shadow_iou=scores,layers=layers)
    (root/'results.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps({k:v for k,v in info.items() if k!='layers'}),len(layers),'layers','unsupported',sum(x['unsupported_from_below'] for x in layers),flush=True)
    for i,im in enumerate(ims):Image.fromarray(255*(1-im[::-1])).save(root/f'projection-{i}.png')
    w=int(sys.argv[1]) if len(sys.argv)>1 else 1000
    Image.fromarray(picture(w,round(w*.75),M)).save(root/'maquette.jpg',quality=94,subsampling=0)

"""Reproducible orthographic dog-silhouette fitting study (not a rig or render test).

Usage: python dog-silhouette-study.py ORIGINAL_DRAWING.png bundle.mjs OUTPUT_DIRECTORY
Requires numpy, scipy, pillow and opencv-python. No network.
The drawing hash and historical mesh provenance are checked independently.
"""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator

REFERENCE = "a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa"
PAIRS = [
((103,160),(107,211)),((145,197),(143,225)),((120,293),(209,279)),((305,233),(366,229)),((445,235),(552,271)),((548,161),(613,227)),((573,126),(621,130)),((540,47),(568,41)),((560,23),(588,38)),((605,44),(633,73)),((641,0),(620,0)),((688,49),(651,60)),((715,104),(696,82)),((756,144),(778,192)),((998,175),(999,230)),((946,222),(946,250)),((750,252),(790,247)),((945,282),(930,273)),((992,323),(981,302)),((900,356),(910,340)),((740,345),(760,311)),((668,438),(660,380)),((650,696),(690,630)),((599,660),(622,574)),((552,481),(566,402)),((532,606),(551,502)),((482,693),(538,566)),((425,641),(501,531)),((414,501),(473,382)),((320,499),(339,407)),((255,650),(230,558)),((194,696),(177,604)),((145,641),(155,552)),((190,487),(213,400)),((0,501),(0,439)),((55,438),(82,384)),((96,403),(173,323)),((41,342),(157,282)),((18,260),(105,218))]
def study(drawing, bundle, out):
    assert hashlib.sha256(drawing.read_bytes()).hexdigest()==REFERENCE, "wrong reference"
    m=json.loads(re.search(r'const data=(\[.*?\]);',bundle.read_text(),re.S)[1])[0]
    assert m['name']=='Dog'
    meshes=[(np.frombuffer(base64.b64decode(q['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(q['f']),'<u4').reshape(-1,3)) for q in m['meshes']]
    v=meshes[0][0]; xmin=v[:,0].min(); ymax=v[:,1].max(); width=np.ptp(v[:,0])
    X=np.array([p[0] for p in PAIRS],float)/1000; Y=np.array([p[1] for p in PAIRS],float)/1000
    X=np.vstack([X,[[.35,.36],[.52,.37],[.64,.23],[.83,.19],[.82,.31],[.26,.55],[.47,.58],[.64,.57]]])
    Y=np.vstack([Y,[[.36,.31],[.54,.34],[.68,.19],[.85,.22],[.84,.29],[.25,.46],[.51,.47],[.64,.50]]])
    ref=np.array(Image.open(drawing).convert('L').crop((95,485,1330,1280)))
    ink=(ref<120).astype(np.uint8)*255
    ink[520:,1000:]=0
    ink=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    contours,_=cv2.findContours(ink,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    ref=np.zeros_like(ink);cv2.drawContours(ref,[max(contours,key=cv2.contourArea)],-1,255,-1)
    yy,xx=np.where(ref>127);ref=ref[yy.min():yy.max()+1,xx.min():xx.max()+1]
    ref=cv2.resize(ref,(1000,round(ref.shape[0]*1000/ref.shape[1])))>127
    canvas=np.zeros((730,1020),np.uint8);canvas[10:10+ref.shape[0],10:1010]=ref*255
    def raster(verts):
        mask=np.zeros_like(canvas)
        for p,(_,faces) in zip(verts,meshes):
            pix=np.rint(p*1000+10).astype(np.int32)
            for tri in faces: cv2.fillConvexPoly(mask,pix[tri],255)
        return mask
    def iou(a,b): return float(((a>0)&(b>0)).sum()/((a>0)|(b>0)).sum())
    q=[np.c_[(v[:,0]-xmin)/width,(ymax-v[:,1])/width] for v,f in meshes]
    orig=raster(q)
    warp=RBFInterpolator(X,Y-X,kernel='thin_plate_spline',smoothing=.009)
    strength=.96
    mask=raster([p+strength*warp(p) for p in q])
    gy,gx=np.mgrid[0:.71:.003,0:1.01:.003]
    p=np.vstack([np.c_[gx.ravel(),gy.ravel()],q[0]])
    dx=np.array([1e-4,0]);dy=np.array([0,1e-4])
    jx=(warp(p+dx)-warp(p-dx))/2e-4;jy=(warp(p+dy)-warp(p-dy))/2e-4
    det=(1+strength*jx[:,0])*(1+strength*jy[:,1])-strength**2*jx[:,1]*jy[:,0]
    result={'bounds':[float(xmin),float(ymax),float(width)],'strength':strength,'smooth':.009,'centres':X.tolist(),'coefficients':warp._coeffs.tolist(),'shift':warp._shift.tolist(),'scale':warp._scale.tolist(),'reference_sha256':REFERENCE,'bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'baseline_iou':iou(orig,canvas),'candidate_iou':iou(mask,canvas),'sampled_min_jacobian':float(det.min())}
    assert result['candidate_iou']>result['baseline_iou']+.2
    assert result['sampled_min_jacobian']>0
    out.mkdir(parents=True,exist_ok=True)
    (out/'dog-warp-coeff.json').write_text(json.dumps(result,indent=2))
    rgb=np.zeros((*mask.shape,3),np.uint8)
    rgb[canvas>0]=[40,130,145];rgb[mask>0]=[214,147,71];rgb[(mask>0)&(canvas>0)]=[225,229,208]
    Image.fromarray(rgb).save(out/'dog-warp-overlay.png')
    print(json.dumps({k:result[k] for k in ('baseline_iou','candidate_iou','sampled_min_jacobian','bundle_sha256')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('drawing',type=Path);p.add_argument('bundle',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();study(a.drawing,a.bundle,a.output)

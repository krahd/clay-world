"""Diagnostic front orthographic correspondence to the original hand drawing.
Usage: python orange-silhouette-study.py DRAWING.png bundle.mjs OUTPUT
Coordinates are an interpreted outer-stroke contour, not automatic segmentation
or 3D ground truth. The 1408x1056 drawing is cropped (290,660,520,1056),
resized to 390x672 and placed at (135,24) in a 660x720 coordinate field.
"""
import argparse, base64, hashlib, json, re
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator
REFERENCE='a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa'
HEAD=[(160,90),(175,97),(211,130),(245,159),(263,168),(274,147),(287,81),(296,49),(304,54),(309,85),(309,151),(311,168),(323,153),(340,111),(357,85),(366,81),(374,94),(374,171),(380,181),(394,172),(409,154),(425,145),(435,150),(442,171),(446,211),(454,227),(477,233),(493,246),(505,270),(485,283),(457,294),(434,313),(420,325),(430,338),(456,354),(468,382),(484,429),(465,452),(435,481),(401,511),(351,535),(301,541),(267,533),(237,518),(216,498),(200,471),(193,439),(189,400),(194,365),(205,328),(222,298),(239,264),(241,247),(215,199),(186,151),(168,117)]
BODY=[(301,534),(344,534),(348,582),(383,595),(394,578),(400,556),(413,524),(425,519),(432,528),(424,560),(445,542),(459,536),(462,544),(449,565),(441,581),(451,588),(438,593),(424,604),(410,615),(391,602),(376,609),(363,616),(369,629),(377,638),(371,646),(390,653),(405,661),(402,669),(371,682),(344,673),(316,662),(306,670),(286,688),(253,690),(249,683),(264,670),(283,655),(285,648),(311,644),(304,630),(289,625),(274,625),(264,618),(249,628),(233,623),(190,604),(214,605),(240,614),(228,596),(210,571),(231,582),(258,601),(278,612),(296,612),(307,593)]
PAIRS=[((130,58),(160,90)),((180,86),(214,133)),((232,136),(263,168)),((240,78),(286,84)),((268,53),(297,49)),((295,75),(308,88)),((315,110),(310,166)),((338,64),(342,109)),((370,20),(364,81)),((397,45),(374,98)),((402,113),(380,181)),((445,86),(409,154)),((487,65),(425,145)),((509,91),(440,171)),((486,140),(446,211)),((540,144),(477,233)),((573,170),(505,270)),((544,198),(472,288)),((480,212),(436,310)),((515,277),(424,334)),((527,337),(471,385)),((509,392),(484,429)),((440,454),(435,481)),((371,493),(351,535)),((310,505),(301,541)),((250,493),(267,533)),((173,450),(216,498)),((112,389),(193,439)),((87,330),(189,400)),((112,265),(205,328)),((155,197),(239,264)),((171,149),(215,199)),((235,218),(268,258)),((370,204),(355,252)),((301,305),(299,377)),((270,340),(278,411)),((347,336),(351,432)),((215,375),(277,489)),((300,415),(313,510)),((395,368),(366,467)),((307,465),(326,528)),((268,552),(310,587)),((350,548),(348,582)),((224,569),(278,612)),((180,550),(240,597)),((140,522),(210,571)),((96,580),(190,603)),((153,634),(249,628)),((188,614),(264,618)),((255,621),(304,630)),((385,571),(383,595)),((450,529),(425,519)),((487,487),(432,528)),((501,523),(459,536)),((535,540),(462,544)),((513,570),(441,581)),((488,607),(410,615)),((410,618),(376,609)),((350,621),(363,616)),((250,648),(285,648)),((230,671),(249,683)),((282,700),(286,688)),((308,682),(307,650)),((365,698),(371,682)),((385,675),(405,661)),((330,650),(349,646))]
def run(drawing,bundle,out):
    assert hashlib.sha256(drawing.read_bytes()).hexdigest()==REFERENCE
    m=next(x for x in json.loads(re.search(r'const data=(\[.*?\]);',bundle.read_text(),re.S)[1]) if x['name']=='Orange figure')
    meshes=[(np.frombuffer(base64.b64decode(g['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(g['f']),'<u4').reshape(-1,3)) for g in m['meshes']]
    v=np.concatenate([a for a,f in meshes]);lo=v.min(0);hi=v.max(0);xmid=float((lo[0]+hi[0])/2);ymax=float(hi[1]);height=float(hi[1]-lo[1]);scale=680/height
    q=[np.c_[(a[:,0]-xmid)*scale+330,(ymax-a[:,1])*scale+20]/1000 for a,f in meshes]
    shape=(720,660);ref=np.zeros(shape,np.uint8);cv2.fillPoly(ref,[np.array(HEAD,np.int32),np.array(BODY,np.int32)],255)
    def raster(qs):
        mask=np.zeros(shape,np.uint8)
        for p,(_,faces) in zip(qs,meshes):
            pix=np.rint(p*1000).astype(np.int32)
            for tri in faces:cv2.fillConvexPoly(mask,pix[tri],255)
        return mask
    def iou(a,b):return float(((a>0)&(b>0)).sum()/((a>0)|(b>0)).sum())
    base=raster(q);baseline=iou(base,ref)
    X=np.array([p[0] for p in PAIRS],float)/1000;Y=np.array([p[1] for p in PAIRS],float)/1000
    gy,gx=np.mgrid[0:.72:.006,0:.66:.006];sample=np.vstack([np.c_[gx.ravel(),gy.ravel()],np.concatenate(q)])
    dx=np.array([1e-4,0]);dy=np.array([0,1e-4]);candidates=[]
    for smooth in (.003,.008,.016,.032,.064):
        warp=RBFInterpolator(X,Y-X,kernel='thin_plate_spline',smoothing=smooth)
        jx=(warp(sample+dx)-warp(sample-dx))/2e-4;jy=(warp(sample+dy)-warp(sample-dy))/2e-4
        for strength in (.45,.6,.75,.9,1.):
            det=(1+strength*jx[:,0])*(1+strength*jy[:,1])-strength**2*jx[:,1]*jy[:,0]
            if det.min()<.10:continue
            mask=raster([p+strength*warp(p) for p in q]);score=iou(mask,ref);candidates.append((score,float(det.min()),smooth,strength,warp,mask))
    assert candidates,'No nonfolding candidate'
    score,det,smooth,strength,warp,mask=max(candidates,key=lambda x:x[0]);out.mkdir(parents=True,exist_ok=True)
    result={'reference_sha256':REFERENCE,'bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'bounds':[xmid,ymax,height],'baseline_iou':baseline,'candidate_iou':score,'sampled_min_jacobian':det,'smoothing':smooth,'strength':strength,'centres':X.tolist(),'coefficients':warp._coeffs.tolist(),'shift':warp._shift.tolist(),'scale':warp._scale.tolist(),'reference_trace':'manual outer-stroke interpretation; no 3D ground truth'}
    (out/'orange-warp-coeff.json').write_text(json.dumps(result,indent=2))
    rgb=np.zeros((*shape,3),np.uint8);rgb[ref>0]=[40,130,145];rgb[mask>0]=[214,147,71];rgb[(mask>0)&(ref>0)]=[225,229,208];Image.fromarray(rgb).save(out/'orange-warp-overlay.png')
    print(json.dumps({k:result[k] for k in ('bounds','baseline_iou','candidate_iou','sampled_min_jacobian','smoothing','strength','bundle_sha256')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('drawing',type=Path);p.add_argument('bundle',type=Path);p.add_argument('output',type=Path);a=p.parse_args();run(a.drawing,a.bundle,a.output)

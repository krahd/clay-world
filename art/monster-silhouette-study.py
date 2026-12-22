"""Diagnostic orthographic reconstruction from the exact original drawing.
Usage: python monster-silhouette-study.py DRAWING.png bundle.mjs OUTPUT
The contour is a hand-traced interpretation in the stated reference crop, not a
claimed pixel-exact segmentation or a 3D ground-truth model. No network.
"""
import argparse, base64, hashlib, json, re
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator

REFERENCE='a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa'
# Coordinates on 1000 x 607 view of crop (620,420,1320,845) of 1408 x 1056 drawing.
# The intended outer stroke is selected where several exploratory lines overlap.
CONTOUR=[(18,208),(43,195),(83,194),(135,203),(185,222),(231,238),(264,235),(272,174),(283,156),(310,165),(347,181),(340,150),(359,158),(379,130),(394,138),(408,181),(427,143),(446,148),(469,110),(480,117),(504,140),(523,134),(546,87),(560,94),(580,113),(600,132),(616,115),(633,74),(649,72),(676,87),(700,103),(719,82),(732,113),(758,133),(780,116),(810,108),(850,87),(897,53),(933,20),(948,10),(967,14),(977,34),(974,61),(959,102),(932,142),(896,178),(860,216),(895,212),(946,210),(980,207),(960,231),(930,248),(892,264),(858,278),(890,291),(934,306),(970,323),(947,334),(903,336),(822,326),(871,348),(912,382),(911,398),(897,414),(869,418),(820,407),(766,396),(810,423),(852,446),(877,461),(856,489),(827,519),(793,541),(753,543),(716,537),(659,552),(590,570),(528,579),(467,580),(406,578),(367,591),(351,583),(355,562),(369,514),(380,475),(381,446),(372,431),(355,435),(329,459),(300,500),(273,533),(260,532),(252,520),(252,503),(267,454),(284,400),(278,378),(267,373),(249,386),(233,422),(214,452),(197,467),(180,460),(171,439),(177,406),(198,372),(231,347),(282,324),(255,316),(218,315),(182,334),(141,355),(117,355),(99,345),(94,332),(109,320),(150,310),(202,301),(264,278),(238,271),(189,270),(151,263),(105,285),(83,289),(57,276),(34,252),(19,228)]
# Ordered approximate source/target landmark pairs, augmented by interior facial anchors.
PAIRS=[((10,139),(18,213)),((80,93),(82,197)),((200,118),(224,235)),((259,165),(265,234)),((250,60),(284,156)),((345,118),(345,179)),((375,80),(378,132)),((425,108),(427,146)),((486,20),(469,110)),((530,82),(523,134)),((615,10),(635,75)),((643,79),(680,100)),((698,51),(719,82)),((740,132),(769,121)),((884,47),(943,12)),((989,133),(974,49)),((866,235),(860,216)),((916,258),(978,211)),((798,305),(858,278)),((799,329),(967,323)),((712,353),(826,327)),((768,423),(911,385)),((666,400),(766,396)),((660,443),(875,460)),((591,449),(742,539)),((535,521),(580,570)),((499,451),(503,575)),((435,468),(433,578)),((359,554),(355,583)),((332,475),(370,446)),((291,482),(266,532)),((264,421),(269,454)),((176,442),(194,465)),((174,381),(232,349)),((101,355),(98,333)),((136,316),(200,302)),((114,290),(264,278)),((168,258),(272,254)),((55,202),(100,285)),((375,215),(430,285)),((625,155),(663,258)),((480,330),(570,462)),((490,215),(523,290)),((500,410),(560,531)),((720,290),(765,350)),((290,300),(325,350)),((560,100),(561,156))]

def run(drawing,bundle,out):
    assert hashlib.sha256(drawing.read_bytes()).hexdigest()==REFERENCE
    m=next(x for x in json.loads(re.search(r'const data=(\[.*?\]);',bundle.read_text(),re.S)[1]) if x['name']=='Monster')
    meshes=[(np.frombuffer(base64.b64decode(g['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(g['f']),'<u4').reshape(-1,3)) for g in m['meshes']]
    v=meshes[0][0]; xmin=float(v[:,0].min()); ymax=float(v[:,1].max()); width=float(np.ptp(v[:,0])); scale=980/width
    q=[np.c_[(a[:,0]-xmin)*scale+10,(ymax-a[:,1])*scale+10]/1000 for a,f in meshes]
    shape=(650,1020)
    ref=np.zeros(shape,np.uint8); cv2.fillPoly(ref,[np.array(CONTOUR,np.int32)],255)
    def raster(qs):
        mask=np.zeros(shape,np.uint8)
        for p,(_,faces) in zip(qs,meshes):
            pix=np.rint(p*1000).astype(np.int32)
            for tri in faces: cv2.fillConvexPoly(mask,pix[tri],255)
        return mask
    def iou(a,b):return float(((a>0)&(b>0)).sum()/((a>0)|(b>0)).sum())
    base=raster(q); baseline=iou(base,ref)
    X=np.array([p[0] for p in PAIRS],float)/1000;Y=np.array([p[1] for p in PAIRS],float)/1000
    gy,gx=np.mgrid[0:.65:.006,0:1.02:.006]; sample=np.vstack([np.c_[gx.ravel(),gy.ravel()],np.concatenate(q)])
    dx=np.array([1e-4,0]);dy=np.array([0,1e-4]); candidates=[]
    for smooth in (.003,.008,.016,.032,.064):
        warp=RBFInterpolator(X,Y-X,kernel='thin_plate_spline',smoothing=smooth)
        jx=(warp(sample+dx)-warp(sample-dx))/2e-4;jy=(warp(sample+dy)-warp(sample-dy))/2e-4
        for strength in (.45,.6,.75,.9,1.):
            det=(1+strength*jx[:,0])*(1+strength*jy[:,1])-strength**2*jx[:,1]*jy[:,0]
            if det.min()<.08:continue
            mask=raster([p+strength*warp(p) for p in q]);score=iou(mask,ref)
            candidates.append((score,float(det.min()),smooth,strength,warp,mask))
    assert candidates,'No nonfolding candidate'
    score,det,smooth,strength,warp,mask=max(candidates,key=lambda x:x[0]);out.mkdir(parents=True,exist_ok=True)
    result={'reference_sha256':REFERENCE,'bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'bounds':[xmin,ymax,width],'baseline_iou':baseline,'candidate_iou':score,'sampled_min_jacobian':det,'smoothing':smooth,'strength':strength,'centres':X.tolist(),'coefficients':warp._coeffs.tolist(),'shift':warp._shift.tolist(),'scale':warp._scale.tolist(),'reference_trace':'manual outer-stroke interpretation; no 3D ground truth'}
    (out/'monster-warp-coeff.json').write_text(json.dumps(result,indent=2))
    rgb=np.zeros((*shape,3),np.uint8);rgb[ref>0]=[40,130,145];rgb[mask>0]=[214,147,71];rgb[(mask>0)&(ref>0)]=[225,229,208];Image.fromarray(rgb).save(out/'monster-warp-overlay.png')
    print(json.dumps({k:result[k] for k in ('baseline_iou','candidate_iou','sampled_min_jacobian','smoothing','strength','bundle_sha256')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('drawing',type=Path);p.add_argument('bundle',type=Path);p.add_argument('output',type=Path);a=p.parse_args();run(a.drawing,a.bundle,a.output)

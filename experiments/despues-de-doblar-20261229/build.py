"""Two contact prints from opposite faces of one imaginary folded sheet.
All geometry and pigment are generated here; no external assets.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
import base64
P=Path(__file__).resolve().parent
W,H=1050,1470
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(61722)
# The crest network is composed rather than randomly tessellated. Each polyline
# follows a continuous fold; sign identifies which face is raised at that fold.
folds=[
 (1,9,1.00,[(96,70),(172,241),(282,363),(344,525),(390,661),(510,740),(590,874),(630,1080),(746,1390)]),
 (-1,12,.91,[(940,96),(813,227),(721,345),(661,503),(562,600),(390,661),(253,721),(65,844)]),
 (-1,8,.82,[(170,247),(369,290),(470,402),(527,530),(562,600),(595,673),(692,731),(900,796)]),
 (1,7,.72,[(813,227),(869,358),(784,474),(661,503),(527,530),(344,525),(192,465),(69,412)]),
 (1,11,.88,[(90,1128),(214,1008),(344,929),(437,842),(510,740),(562,600),(721,345),(846,182)]),
 (-1,13,1.05,[(990,1271),(810,1172),(630,1080),(492,1137),(322,1250),(255,1444)]),
 (1,6,.65,[(990,967),(848,914),(745,841),(692,731),(595,673)]),
 (-1,5,.67,[(344,929),(401,1012),(492,1137),(510,1292),(551,1415)]),
 (1,6,.64,[(282,363),(353,354),(470,402),(563,433),(661,503)]),
 (-1,7,.75,[(214,1008),(165,919),(253,721),(344,525)]),
 (1,4,.45,[(745,841),(732,973),(810,1172),(861,1360)]),
 (-1,4,.49,[(563,433),(603,358),(640,216),(691,66)]),
 (1,5,.46,[(192,465),(139,564),(112,695),(65,844)]),
 (-1,5,.53,[(746,1390),(811,1378),(928,1401)]),
 (1,4,.37,[(96,70),(217,86),(312,157),(369,290)]),
 (-1,4,.38,[(900,796),(944,716),(957,598),(982,528)]),
]
# Slightly distort the geometry continuously: this does not add disconnected marks.
Xw=X+8*np.sin(Y/87)+3*np.sin(Y/19+X/70)
Yw=Y+7*np.sin(X/73)+3*np.sin(X/23-Y/83)
height=np.zeros_like(X)
for sign,width,amp,pts in folds:
    pts=np.array(pts,dtype=np.float32)
    d2=np.full_like(X,1e8); along=np.zeros_like(X)
    lens=np.linalg.norm(np.diff(pts,axis=0),axis=1); total=lens.sum(); pos=0
    for (ax,ay),(bx,by),ln in zip(pts[:-1],pts[1:],lens):
        dx,dy=bx-ax,by-ay
        t=np.clip(((Xw-ax)*dx+(Yw-ay)*dy)/(ln*ln),0,1)
        ds=(Xw-ax-t*dx)**2+(Yw-ay-t*dy)**2
        m=ds<d2; along=np.where(m,(pos+t*ln)/total,along);d2=np.minimum(d2,ds);pos+=ln
    # Fold tips fade; crest density changes along the crease.
    taper=np.clip(np.minimum(along,1-along)*12,0,1)**.7
    modulation=.82+.18*np.sin(along*32+width)
    height+=sign*amp*taper*modulation*(.77*np.exp(-d2/(2*width**2))+.23*np.exp(-d2/(2*(width*3.5)**2)))
# Low-frequency deformation and mottled pressure create incomplete contact.
noise=rng.standard_normal((H,W),dtype=np.float32)
coarse=gaussian_filter(noise,15);coarse/=coarse.std()
small=gaussian_filter(noise,1.2);small/=small.std()
height+=.032*coarse+.028*np.sin(X/110+Y/92)
# uneven rectangular paper boundary, a narrow unprinted margin on both plates
edge=np.minimum.reduce([X-36+4*np.sin(Y/19),W-38-X+3*np.sin(Y/31),Y-37+4*np.sin(X/23),H-38-Y+4*np.sin(X/28)])
mask=np.clip(edge/5,0,1)
pressure=.84+.13*np.sin(X/196-Y/143)+.095*np.sin(Y/67+X/131)+.08*coarse
# Common tooth and pressure, opposite contact faces. Turning the sheet reverses x.
# Pigment lays down in clusters rather than representing a lighting simulation.
base=np.array([239,232,214],np.float32)
colors=[np.array([39,53,66]),np.array([116,42,30])]
images=[]
for k,sign in enumerate([1,-1]):
    raised=np.maximum(0,sign*height)
    coverage=np.clip((raised*pressure-.055)*1.52,0,.94)**.82
    coverage*=np.clip(.85+.15*small+.12*noise,0,1)*mask
    # very light particulate offset where the fold shoulders meet the plate
    coverage+=np.clip((raised-.045)*.032,0,.025)*mask*np.maximum(0,noise)
    coverage=np.clip(coverage,0,.89)
    # paper fibres; no surrounding digital shadow
    paper=base[None,None,:]+(1.0*noise+.65*small+.6*coarse)[:,:,None]
    rgb=paper*(1-coverage[:,:,None])+colors[k][None,None,:]*coverage[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    if k: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    images.append(im)
# Paired edition, sized like adjacent sheets with a narrow neutral seam.
margin=42; gap=38
canvas=Image.new('RGB',(W*2+gap+2*margin,H+2*margin),(223,216,200))
for i,im in enumerate(images):canvas.paste(im,(margin+i*(W+gap),margin))
canvas.save(P/'diptych.jpg',quality=94,subsampling=0,optimize=True)
b64=base64.b64encode((P/'diptych.jpg').read_bytes()).decode()
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Después de doblar</title><style>*{box-sizing:border-box}body{margin:0;background:#e9e3d6;color:#4d473d;font:15px Georgia,serif}main{max-width:1540px;margin:auto;padding:clamp(12px,3vw,48px);min-height:100svh;display:grid;align-content:center;gap:14px}header{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap}h1{font-size:19px;font-weight:400;margin:0}p{margin:0;font-size:13px}img{width:100%;height:auto;display:block}a{color:inherit}footer{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap} @media(max-width:600px){main{min-height:100svh;padding:12px}h1{font-size:17px}}</style><main><header><h1>Después de doblar</h1><p>Dos impresiones de contacto</p></header><img alt="Dos hojas de papel marfil; sobre la izquierda, crestas discontinuas de tinta azul negruzca; sobre la derecha, marcas en óxido rojo, invertidas respecto de las crestas de la primera. Las líneas forman una red irregular de pliegues y zonas sin impresión." src="data:image/jpeg;base64,'''+b64+'''"><footer><p>Una misma hoja. Anverso y reverso.</p><a download="despues-de-doblar.jpg" href="data:image/jpeg;base64,'''+b64+'''">Guardar imagen</a></footer></main></html>'''
(P/'index.html').write_text(html,encoding='utf-8')

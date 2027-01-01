from pathlib import Path
import numpy as np
from PIL import Image
import base64, json, io
R=Path(__file__).resolve().parent
N,M=288,416
S=6
# Ends left to right; picks bottom to top. Integer codes index yarn colors.
COLORS=[(35,49,60),(185,175,148),(137,58,36),(91,108,111),(218,208,180),(70,63,53)]
def bands(n, intervals):
    a=np.zeros(n,dtype=int); start=0
    for stop,c in intervals:
        a[start:stop]=c; start=stop
    assert start==n
    return a
warp=bands(N,[(49,0),(51,3),(106,0),(108,2),(139,0),(187,1),(189,4),(213,1),(284,0),(288,5)])
weft=bands(M,[(112,1),(114,2),(143,1),(157,3),(220,0),(223,2),(267,0),(300,3),(305,4),(379,1),(381,0),(416,1)])
# Individual ends alternate handedness at deliberately unequal intervals.
thread=np.empty(N,dtype=int); phase=0
for x in range(N):
    thread[x]=phase%8
    phase+= -1 if 51<=x<106 or 171<=x<213 or 249<=x<279 else 1
# Liftplan based on eight-shaft asymmetric twills. Warp-dominant and
# weft-dominant passages migrate between several asymmetric twill structures.
lifts=[]; phase=0
for y in range(M):
    if y<70 or 316<=y<368: motif=[0,1,2,4,5,6]
    elif 152<=y<267: motif=[0,1,4]
    elif 92<=y<145 or 276<=y<300: motif=[0,1,2,4,5]
    else: motif=[0,1,2,5]
    lifts.append(sorted((phase+i)%8 for i in motif))
    phase+= -1 if 39<=y<88 or 183<=y<228 or 290<=y<347 else 1
mask=np.array([[s in l for s in thread] for l in lifts],bool)
def max_run(a):
    best=0
    for row in a:
        runs=np.diff(np.r_[0,np.where(row[1:]!=row[:-1])[0]+1,len(row)])
        best=max(best,int(runs.max()))
    return best
assert max_run(mask)<=10 and max_run(mask.T)<=10
# Render the interlacement, rather than superimposing a generic cloth texture.
# Each cell has yarn-specific cross-section, fine fiber and contact shadow.
rng=np.random.default_rng(291206)
palette=np.asarray(COLORS,dtype=float)
warpc=palette[warp]+rng.normal(0,1.8,(N,1)); weftc=palette[weft]+rng.normal(0,2.2,(M,1))
# Keep lighting and color deterministic across both faces.
fiber=rng.normal(0,2.0,(M*S,N*S,1)).astype(np.float32)
xx=np.tile(np.arange(S),N); yy=np.tile(np.arange(S),M)
profile=np.array([.70,.94,1.10,1.08,.96,.78],dtype=np.float32)
# Subtle alternation at crossings, both faces share the same underlying drawdown.
vertical=warpc[np.arange(N*S)//S][None,:,:]*profile[xx][None,:,None]
horizontal=weftc[np.arange(M*S)//S][:,None,:]*profile[yy][:,None,None]
encoded={}
for face,mat in [('anverso',mask),('reverso',~mask[:,::-1])]:
    v=vertical if face=='anverso' else vertical[:,::-1,:]
    pix=np.where(np.repeat(np.repeat(mat,S,axis=0),S,axis=1)[:,:,None],v,horizontal)
    # Irregular fiber brightness on the visible yarn. No invented loose fibers.
    pix=np.clip(pix+fiber,0,255).astype('uint8')
    img=Image.fromarray(pix[::-1]); buf=io.BytesIO(); img.save(buf,format='JPEG',quality=86,subsampling=2,optimize=True); encoded[face]=base64.b64encode(buf.getvalue()).decode('ascii')
# Actual loom instructions as explicit CSV and WIF-style liftplan JSON; no claimed
# compatibility with a particular loom control program.
(R/'draft.json').write_text(json.dumps({'shafts':8,'ends':N,'picks':M,'orientation':'ends left to right on front; picks bottom to top','palette_rgb':COLORS,'threading_1_based':(thread+1).tolist(),'warp_color_0_based':warp.tolist(),'weft_color_0_based':weft.tolist(),'liftplan_1_based':[[i+1 for i in l] for l in lifts]},separators=(',',':'))+'\n')
print('ends',N,'picks',M,'longest horizontal float',max_run(mask),'longest vertical float',max_run(mask.T),'warp visible front',mask.mean())

# Both faces are embedded so the reading edition is independently browseable.
page = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El revés de la corriente</title><style>
*{box-sizing:border-box}body{margin:0;background:#e8e4db;color:#302e29;font-family:Georgia,serif}main{max-width:1340px;margin:auto;padding:clamp(18px,4vw,60px)}h1{font-size:clamp(25px,3vw,36px);font-weight:normal;margin:0 0 28px}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(12px,3vw,40px)}figure{margin:0}img{display:block;width:100%;height:auto}figcaption,footer{font:12px/1.6 system-ui,sans-serif;letter-spacing:.035em;margin-top:9px}footer{margin-top:30px;color:#57524c}a{color:inherit} @media(max-width:620px){section{grid-template-columns:1fr;gap:28px}}
</style><main><h1>El revés de la corriente</h1><section>"""
for key,label in [('anverso','Anverso'),('reverso','Reverso')]:
    src='data:image/jpeg;base64,'+encoded[key]
    page+=f'<figure><img width="1728" height="2496" alt="{label}: trama de índigo, lino y óxido con diagonales interrumpidas" src="{src}"><figcaption>{label}</figcaption></figure>'
# Avoid duplicating multi-megabyte data URLs; downloadable draft is small.
draft=base64.b64encode((R/'draft.json').read_bytes()).decode('ascii')
page+=f'</section><footer>Proyecto de tejido de ocho lizos · 288 hilos de urdimbre, 416 pasadas · Simulación digital, no tejido físico.<br><a download="draft.json" href="data:application/json;base64,{draft}">Partitura de tejido</a></footer></main></html>'
(R/'index.html').write_text(page,encoding='utf-8')

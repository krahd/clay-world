from pathlib import Path
from playwright.sync_api import sync_playwright
import re,sys,json,base64,io
from PIL import Image
import numpy as np
first=Path(sys.argv[1]); second=Path(sys.argv[2]); out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
def html(root):
 code='\n'.join(re.sub(r'^import .*?;\n','',(root/'src'/f'{n}.mjs').read_text(),flags=re.M).replace('export ','') for n in ('model','render'))
 return '<!doctype html><html><style>html{background:#1b2224}body{margin:0;display:grid;place-items:center;height:100vh}</style><canvas></canvas><script type="module">'+code+'''\nconst draw=renderer(document.querySelector('canvas'));window.renderAt=(t,x,y,o,translucent)=>{const s=create();Object.assign(s,{time:t,x,y,opening:o});const pixels=draw.draw(s,{translucent});return {pixels,png:document.querySelector('canvas').toDataURL()};};</script></html>'''
def frame(page,t,x,y,o,trans=True):
 r=page.evaluate('(a)=>window.renderAt(...a)',[t,x,y,o,trans]);im=Image.open(io.BytesIO(base64.b64decode(r['png'].split(',')[1])));return np.array(im),r['pixels'],im
summary={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for label,root in [('first',first),('reverberation',second)]:
  ctx=b.new_context(offline=True,viewport={'width':640,'height':640});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html(root));page.wait_for_function('window.renderAt!==undefined')
  closed0,_,im=frame(page,0,0,0,0);im.save(out/f'{label}-matched-closed-t0.png')
  closed6,_,im=frame(page,6,0,0,0);im.save(out/f'{label}-matched-closed-t6.png')
  opaque,_,_=frame(page,6,0,0,0,False)
  a,n,im=frame(page,0,0,0,1);im.save(out/f'{label}-matched-open-t0.png');b6,m,im=frame(page,6,0,0,1);im.save(out/f'{label}-matched-open-t6.png')
  edge,k,im=frame(page,6,.74,0,1);im.save(out/f'{label}-matched-rim-t6.png')
  mask=closed0[:,:,3]>0
  def stats(a,b):
   d=np.abs(a[:,:,:3].astype(np.int16)-b[:,:,:3].astype(np.int16))[mask]
   return {'mean_abs_channel_difference':float(d.mean()),'pixels_any_channel_difference_ge_8':int(np.sum(d.max(axis=1)>=8)),'pixels_any_channel_difference_ge_2':int(np.sum(d.max(axis=1)>=2))}
  summary[label]={'shell_pixels':int(mask.sum()),'closed_t0_to_t6':stats(closed0,closed6),'closed_t6_vs_opaque':stats(closed6,opaque),'open_t0_to_t6':stats(a,b6),'centre_open_pixels':n,'rim_open_pixels':k}
  assert not errors,errors;ctx.close()
 b.close()
(out/'comparison.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))

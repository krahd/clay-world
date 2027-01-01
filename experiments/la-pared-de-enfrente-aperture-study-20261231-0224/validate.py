from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import base64,hashlib,io,json
P=Path(__file__).resolve().parent
parent=P.parent/'la-pared-de-enfrente-20261231-0206'/'preview.html'
if not parent.exists(): parent=P.parent.parent/'dependency'/'original.html'
names=['original','without-branch','open-aperture']; times=[0,25,48,68,96]; frames={}; results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name in names:
  page=b.new_page(viewport={'width':1280,'height':900}); errors=[]; external=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content((parent if name=='original' else P/(name+'.html')).read_text());page.wait_for_function('!document.getElementById("play").disabled')
  hashes=[]
  for t in times:
   page.evaluate('(t)=>{const e=document.getElementById("seek");e.value=t;e.dispatchEvent(new Event("input"))}',t)
   raw=base64.b64decode(page.locator('canvas').evaluate('(e)=>e.toDataURL().split(",")[1]'))
   frames[name,t]=Image.open(io.BytesIO(raw)).convert('RGB'); hashes.append(hashlib.sha256(raw).hexdigest())
  page.locator('#play').click();page.wait_for_timeout(450);assert float(page.locator('#seek').input_value())>0
  page.locator('#play').click();assert page.locator('#play').inner_text()=='Ver'
  assert not errors and not external
  assert len(set(hashes))==len(times)
  results[name]=dict(frame_sha256=dict(zip(times,hashes)),play_pause=True,errors=errors,external_requests=external)
  page.close()
 b.close()
for t in [0,96]: assert len({results[n]['frame_sha256'][t] for n in names})==1
for t in [25,48,68]: print(t, len({results[n]["frame_sha256"][t] for n in names}))
assert len({results[n]["frame_sha256"][68] for n in names})==3
sheet=Image.new('RGB',(1200,3*316+34),'#1c1b19'); d=ImageDraw.Draw(sheet)
for j,n in enumerate(names): d.text((j*400+10,10),n,fill='white')
for i,t in enumerate([25,48,68]):
 for j,n in enumerate(names):
  sheet.paste(frames[n,t].resize((390,281)),(j*400+5,i*316+34));d.text((j*400+10,i*316+320),str(t)+' s',fill='white')
sheet.save(P/'comparison.jpg',quality=95)
(P/'validation.json').write_text(json.dumps(results,indent=2)+'\n');print('3 browser sessions; 15 captures; matched endpoints and distinct 68-second frames; playback passed')

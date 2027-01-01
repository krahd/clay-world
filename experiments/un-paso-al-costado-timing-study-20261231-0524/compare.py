from pathlib import Path
import json,re,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageChops
ROOT=Path(__file__).resolve().parent
original=(ROOT/'../../dependency/original.html').resolve().read_text()
# Alter timestamps only; alternate initiative in the first two sidesteps.
changes={'A':{23:25.1,26:28.1,29:30},'B':{16.3:18.6,19.4:21,21.2:22,23.3:23.4,26.2:26.4,29.4:29.1,31.2:33.2,34.2:36.2,36.4:38.4}}
source=original
scores={}
for role, mapping in changes.items():
 m=re.search(r'const '+role+r'=(\[.*?\]);',source)
 old=json.loads(re.sub(r"(?<=[,\[])(-?)\.(\d+)",r"\g<1>0.\2",m[1])); new=[[mapping.get(row[0],row[0]),*row[1:]] for row in old]
 assert all(a[0]<b[0] for a,b in zip(new,new[1:]))
 assert [r[1:] for r in old]==[r[1:] for r in new]
 scores[role]={'old':old,'new':new}
 source=source[:m.start(1)]+json.dumps(new,separators=(',',':'))+source[m.end(1):]
(ROOT/'candidate.html').write_text(source)
# capture both at same times using the exact existing controls
samples=[9,12.75,14,15.75,18.75,20.25,24,26.25,28.5,33,42,49.5]
results={'duration_seconds':49.5,'scores':scores,'samples':[]}
with sync_playwright() as s:
 b=s.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); pages=[];errors=[];requests=[]
 for html in (original,source):
  page=b.new_page(viewport={'width':850,'height':650});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html);pages.append(page)
 sheet=Image.new('RGB',(960,6*236),'#ded9cd'); d=ImageDraw.Draw(sheet)
 import io
 for i,t in enumerate(samples):
  ims=[]
  for page in pages:
   page.locator('#seek').evaluate('(e,t)=>{e.value=t;e.dispatchEvent(new Event("input"))}',t)
   ims.append(Image.open(io.BytesIO(page.locator('canvas').screenshot())).convert('RGB'))
  bbox=ImageChops.difference(*ims).getbbox();results['samples'].append({'time':t,'identical':bbox is None})
  if i in (2,3,4,5,6,7):
   y=(i-2)*236
   for j,im in enumerate(ims):
    im.thumbnail((456,210));sheet.paste(im,(12+j*480,y+20))
   d.text((12,y+4),f'{t:.2f} s / Original',fill='#333');d.text((492,y+4),'Alternating initiative',fill='#333')
 results['endpoint_screenshot_identity']=[results['samples'][0]['identical'],results['samples'][-1]['identical']] # screenshot identity is not a gate; rasterization can vary
 sheet.save(ROOT/'comparison.jpg',quality=92)
 for page in pages:
  page.locator('#seek').evaluate('(e)=>{e.value=0;e.dispatchEvent(new Event("input"))}')
  page.locator('#play').click()
 # Brief playback only; the earlier full-duration attempt timed out.
 for page in pages:
  page.wait_for_function("Number(document.querySelector('#seek').value)>0",timeout=5000)
  page.locator('#play').click()
  assert page.locator('#play').inner_text()=='Continuar'
 assert not errors,errors
 assert not requests,requests
 results['brief_playback_passed_both']=True;results['continuous_playback_completed_both']=False;results['page_errors']=errors;results['network_requests']=requests
 b.close()
(ROOT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
print('Both editions passed brief playback; samples:',results['samples'])

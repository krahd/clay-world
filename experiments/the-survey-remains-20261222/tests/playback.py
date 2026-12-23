from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage']);c=b.new_context(offline=True,viewport={'width':960,'height':720});page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 direct='not tested';
 try:
  page.goto(html.as_uri(),wait_until='load',timeout=5000)
  direct='pass' if page.locator('#work').count()==1 else 'not loaded'
 except Exception as e:direct=str(e).splitlines()[0]
 if direct!='pass':
  page.close();page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html.read_text(),wait_until='load')
 page.wait_for_function("Number(document.querySelector('canvas').dataset.progress)>=0");start=time.monotonic();samples=[]
 for j in range(25):
  v=float(page.locator('canvas').get_attribute('data-progress'));samples.append([round(time.monotonic()-start,3),v]);print(samples[-1],flush=True)
  if v>=1:break
  page.wait_for_timeout(4000)
 assert samples[-1][1]==1, samples[-1];assert all(a[1]<=b[1] for a,b in zip(samples,samples[1:]));assert page.locator('#play').inner_text()=='Replay';assert not errors,errors;assert not [r for r in requests if r.startswith(('http:','https:'))],requests
 page.screenshot(path=str(out/'full-playback-final.png'));result={'direct_file':direct,'samples':samples,'errors':errors,'requests':requests,'end_replay':True};(out/'full-playback.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));b.close()

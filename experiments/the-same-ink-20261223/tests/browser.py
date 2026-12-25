import os,sys,time,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text()
with sync_playwright() as p:
 opts={'args':['--no-sandbox']}
 if os.getenv('CHROMIUM_EXECUTABLE'):opts['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
 b=p.chromium.launch(**opts)
 for w,h in [(1100,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce'); errors=[]; requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
  assert page.locator('#play').inner_text()=='Play'
  hashes=[];start=time.monotonic()
  for t in [0,14,27,42,0]:
   page.evaluate('(t)=>artwork.seek(t)',t); hashes.append(hashlib.sha256(page.locator('canvas').screenshot()).hexdigest())
  assert hashes[0]==hashes[-1] and len(set(hashes))==4
  assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
  page.locator('#play').click();page.wait_for_timeout(700);page.locator('#play').click();assert float(page.locator('#seek').input_value())>0
  page.evaluate('artwork.seek(42)');assert page.locator('#play').inner_text()=='Replay';page.locator('#play').click();page.wait_for_timeout(300);assert float(page.locator('#seek').input_value())<3
  assert not errors and not requests,(errors,requests)
  print(w,h,'PASS sampled distinct frames, repeat identity, controls, replay, no requests/errors',round(time.monotonic()-start,2));page.close()
 b.close()

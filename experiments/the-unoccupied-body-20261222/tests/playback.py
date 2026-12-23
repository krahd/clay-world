from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time,hashlib
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage']);context=browser.new_context(offline=True,viewport={'width':1100,'height':830},reduced_motion='no-preference');page=context.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));start=time.monotonic();page.set_content(html,wait_until='load');page.wait_for_function("document.querySelector('canvas').dataset.progress!==undefined");last=-1;samples=[]
 while True:
  progress=float(page.locator('canvas').get_attribute('data-progress'));elapsed=time.monotonic()-start;assert progress>=last;last=progress;samples.append([elapsed,progress]);print(f'{elapsed:.3f} {progress:.5f}',flush=True)
  if progress>=1:break
  assert elapsed<115,'Playback failed to finish in time';page.wait_for_timeout(8000)
 assert page.locator('#play').inner_text()=='Replay';assert not errors and not requests
 final=page.locator('canvas').evaluate('(c)=>c.toDataURL()');page.screenshot(path=str(out/'final.png'));page.locator('#position').focus();page.keyboard.press('Home');page.wait_for_function("document.querySelector('canvas').dataset.progress==='0.00000'");initial=page.locator('canvas').evaluate('(c)=>c.toDataURL()');assert initial==final,'The opening and final canvas must match exactly';page.screenshot(path=str(out/'initial.png'));receipt={'samples':samples,'canvas_identical':True,'canvas_data_url_sha256':hashlib.sha256(final.encode()).hexdigest(),'errors':errors,'requests':requests};(out/'playback.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True);browser.close()

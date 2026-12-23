from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
path=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage']);ctx=b.new_context(offline=True,viewport={'width':1000,'height':800});page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(path.read_text(),wait_until='load') if '--memory' in sys.argv else page.goto(path.as_uri(),wait_until='load');page.wait_for_function("document.querySelector('#plate').naturalWidth===1100");page.locator('#listen').click();page.wait_for_function("document.querySelector('canvas').dataset.playing==='true'");t=time.monotonic();samples=[]
 while time.monotonic()-t<13.5:
  samples.append(page.evaluate("({phase:Number(document.querySelector('canvas').dataset.phase),level:document.querySelector('canvas').audioLevel})"));page.wait_for_timeout(180)
 elapsed=time.monotonic()-t;page.locator('#listen').click();assert samples[-1]['phase']-samples[0]['phase']>1;assert sum(s['level']>.002 for s in samples)>8;assert not errors and all(r.startswith('file:') for r in requests);b.close()
result={'mode':'memory' if '--memory' in sys.argv else 'file','elapsed':elapsed,'phase_delta':samples[-1]['phase']-samples[0]['phase'],'nonzero_audio_signal_samples':sum(s['level']>.002 for s in samples),'samples':samples,'errors':errors,'requests':['local file only' for r in requests]};(out/'revolution.json').write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='samples'})

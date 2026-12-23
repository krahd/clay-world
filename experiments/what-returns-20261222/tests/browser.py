from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,math,time
html=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 for name,opts in [('desktop',dict(viewport={'width':1280,'height':850})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'))]:
  c=b.new_context(**opts);c.set_offline(True);page=c.new_page();page.set_default_timeout(5000);err=[];req=[]
  page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html.read_text());page.screenshot(path=str(out/(name+'-idle.png')))
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert page.locator('#status').bounding_box()['y']+page.locator('#status').bounding_box()['height']<=opts['viewport']['height']
  click=lambda n:page.locator('[data-pitch="'+str(n)+'"]').tap() if name=='portrait' else page.keyboard.press(str([50,53,57,60].index(n)+1))
  click(50);page.wait_for_function('art.snapshot().events.length===1');page.wait_for_function('art.rms()>.008',timeout=2000);local_rms=page.evaluate('art.rms()');page.wait_for_timeout(500);click(53);page.wait_for_timeout(440);click(60)
  page.wait_for_function('art.snapshot().notes.length===3');n=page.evaluate('art.snapshot().notes');assert [x['pitch'] for x in n]==[50,53,60];page.screenshot(path=str(out/(name+'-capture.png')))
  if name=='desktop':
   page.wait_for_function('art.snapshot().phase==="between"',timeout=6000);s=page.evaluate('art.snapshot()');r=[e for e in s['events'] if e['side']==1];assert [e['pitch'] for e in r]==[64,71,74];assert abs((r[0]['t']-s['events'][0]['t'])-5.8)<.001;assert abs((r[2]['t']-r[0]['t'])-1.23*n[-1]['t'])<.001
   page.wait_for_function('art.snapshot().phase==="return" && art.rms()>.008',timeout=4000);remote_rms=page.evaluate('art.rms()');page.screenshot(path=str(out/'desktop-return.png'))
   page.wait_for_function('art.snapshot().phase==="idle" && art.snapshot().voices===0',timeout=6000);end=page.evaluate('art.snapshot()');assert len(end['events'])==6 and all(x['ended'] for x in end['events']);assert page.evaluate('art.rms()')<.003;click(57);page.wait_for_function('art.snapshot().events.length===1');page.locator('#reset').click();page.wait_for_function('art.snapshot().voices===0 && art.snapshot().phase==="idle"');results.append(dict(name=name,local_rms=local_rms,remote_rms=remote_rms,notes=n,events=end['events'],full_cycle=True))
  else:
   page.wait_for_function('art.snapshot().phase==="between"',timeout=6000);page.locator('#reset').tap();page.wait_for_timeout(1900);assert page.evaluate('art.snapshot().phase==="idle" && art.snapshot().voices===0 && art.snapshot().events.length===0');assert page.evaluate('art.rms()')<.003;results.append(dict(name=name,local_rms=local_rms,notes=n,cancelled_before_reply=True))
  assert not err and not req,(err,req);c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

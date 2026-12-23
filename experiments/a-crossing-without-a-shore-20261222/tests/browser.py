from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
report={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,timeout=12000)
 for name,params in [('desktop',{'viewport':{'width':1500,'height':1000}}),('portrait',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':2})]:
  page=b.new_page(**params,reduced_motion='reduce');page.set_default_timeout(8000);page.context.set_offline(True);errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html);page.wait_for_function('shoreTest.state().ready');state=lambda:page.evaluate('shoreTest.state()');paths=lambda:page.evaluate('shoreTest.paths()');digests={};counts={}
  assert state()['t']==0 and not state()['active']
  for t in [0,20,35,50,78]:
   page.evaluate('(t)=>shoreTest.seek(t)',t);counts[t]=paths();digests[t]=hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest()
  page.screenshot(path=str(out/f'{name}-78.png'))
  assert counts[0]=={'n':0,'done':0} and counts[78]=={'n':1250,'done':1250}
  assert all(a['n']<=b['n'] and a['done']<=b['done'] for a,b in zip(list(counts.values()),list(counts.values())[1:])) and len(set(digests.values()))==5
  page.evaluate('shoreTest.seek(20)')
  if name=='desktop':page.locator('#play').focus();page.keyboard.press('Space')
  else:page.locator('#play').tap()
  page.wait_for_function('shoreTest.state().t>20.4')
  if name=='desktop':page.keyboard.press('Space')
  else:page.locator('#play').tap()
  held=state()['t'];page.wait_for_timeout(250);assert state()['t']==held and not state()['active']
  page.locator('#restart').click();assert state()['active'];page.locator('#play').click();assert not state()['active'] and state()['t']<1 and paths()=={'n':0,'done':0}
  assert not errs and not req
  report[name]={'counts':counts,'canvas_sha256':digests,'short_playback':held,'errors':errs,'external_requests':req};(out/'browser.json').write_text(json.dumps(report,indent=2)+'\n');page.close()
 b.close()
assert report['desktop']['canvas_sha256']==report['portrait']['canvas_sha256']
print('desktop and portrait passed; matched canvas digests')

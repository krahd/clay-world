import sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);report={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,timeout=12000)
 for name,params in [('desktop',{'viewport':{'width':1500,'height':1000}}),('portrait',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':2})]:
  page=b.new_page(**params,reduced_motion='reduce');errs=[];req=[]
  page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.context.set_offline(True);page.set_content(html);page.wait_for_function('shoreTest.state().ready');s=lambda:page.evaluate('shoreTest.state()')
  assert s()['t']==0 and not s()['active'];checks={};counts={}
  for t in [0,20,35,50,78]:
   page.evaluate('(t)=>shoreTest.seek(t)',t);counts[t]=page.evaluate('shoreTest.counts()');assert sum(counts[t])==12500
   checks[t]=hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest()
   if name=='desktop' or t in [0,35,78]:page.screenshot(path=str(out/f'{name}-{t}.png'))
  assert counts[0]==[12500,0,0] and counts[78]==[0,0,12500] and len(set(checks.values()))==5
  if name=='desktop':page.locator('#play').focus();page.keyboard.press('Space')
  else:page.locator('#play').tap()
  page.wait_for_function('shoreTest.state().t>.4',timeout=8000)
  if name=='desktop':page.keyboard.press('Space')
  else:page.locator('#play').tap()
  held=s()['t'];page.wait_for_timeout(250);assert s()['t']==held and not s()['active']
  page.locator('#restart').click();assert s()['active'];page.locator('#play').click();assert not s()['active'] and not errs and not req
  report[name]={'counts':counts,'canvas_sha256':checks,'short_playback':held,'errors':errs,'external_requests':req,'passed':True};page.close()
 b.close()
assert report['desktop']['canvas_sha256']==report['portrait']['canvas_sha256']
(out/'browser.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

"""Run with Playwright and installed Chromium as a non-root user with sandbox enabled.
Usage: python tests/browser.py standalone.html evidence-directory
"""
import sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
report={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,timeout=12000)
 for name,params in [('desktop',{'viewport':{'width':1500,'height':1000}}),('portrait',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':2})]:
  page=b.new_page(**params,reduced_motion='reduce');errs=[];requests=[]
  page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.context.set_offline(True);page.set_content(html);page.wait_for_function('window.transitTest?.state().ready',timeout=12000)
  get=lambda:page.evaluate('transitTest.state()'); pixels=lambda:hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest()
  assert get()['seconds']==0 and not get()['playing'];assert page.locator('#play').text_content()=='Begin'
  total=get()['total'];gaps=page.evaluate('transitTest.continuity()');lengths=page.evaluate('transitTest.lengths()');assert len(gaps)==239 and max(gaps)<1e-9 and len(lengths)==240 and abs(sum(lengths)-total)<1e-9
  checks={}
  for t in [0,25,43,55,68,94]:
   page.evaluate('(t)=>transitTest.seek(t)',t);checks[str(t)]=pixels();s=get();assert s['seconds']==t and s['head']-s['tail']<=total*.36+1e-7
   if t in [43,55,68] or name=='desktop':page.screenshot(path=str(out/f'{name}-{t}.png'))
  assert checks['0']==checks['94'] and len(set(checks.values()))==5
  if name=='desktop':page.locator('#play').focus();page.keyboard.press('Space')
  else:page.locator('#play').tap()
  page.wait_for_function('transitTest.state().seconds>.4',timeout=7000)
  if name=='desktop':page.keyboard.press('Space')
  else:page.locator('#play').tap()
  held=get()['seconds'];page.wait_for_timeout(300);assert get()['seconds']==held and not get()['playing']
  if name=='portrait':page.locator('#restart').tap()
  else:page.locator('#restart').click()
  page.wait_for_function('transitTest.state().playing',timeout=4000);assert get()['seconds']<held
  page.locator('#play').click();assert not get()['playing'];assert not errs and not requests
  report[name]={'path_length_pixels':total,'joins':len(gaps),'max_join_gap':max(gaps),'canvas_data_url_sha256':checks,'short_playback_seconds':held,'errors':errs,'external_requests':requests,'passed':True}
  page.close()
 b.close()
assert report['desktop']['canvas_data_url_sha256']==report['portrait']['canvas_data_url_sha256']
(out/'browser.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parents[1];res=[];out=root/'evidence'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for mobile in [False,True]:
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce');pg=c.new_page();errs=[];req=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.set_content((root/'countercast.html').read_text());can=pg.locator('canvas');pg.wait_for_function("document.querySelector('canvas').dataset.marks==='0'");r=can.bounding_box();x=r['x']+r['width']*.5;y=r['y']+r['height']*.5
  pg.locator('#turn').click();ses=None
  if mobile:
   ses=c.new_cdp_session(pg);ses.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
  else:pg.mouse.move(x,y);pg.mouse.down()
  pg.wait_for_function("+document.querySelector('canvas').dataset.marks>140",timeout=20000)
  if mobile:ses.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});ses.detach()
  else:pg.mouse.up()
  pg.locator('#turn').click();n=int(can.get_attribute('data-marks'));pg.wait_for_timeout(250);assert int(can.get_attribute('data-marks'))==n;pg.screenshot(path=out/('cast-hold-portrait.png' if mobile else 'cast-hold-desktop.png'));pg.locator('#renew').click();assert int(can.get_attribute('data-marks'))==0;assert not errs and not req;res.append({'mobile':mobile,'marks':n,'cancelOrReleaseStopped':True,'renewed':True,'errors':errs,'http':req});c.close()
 b.close();(out/'hold-browser.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))

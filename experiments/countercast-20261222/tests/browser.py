from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,time
root=Path(__file__).resolve().parents[1];html=(root/'turning-clay.html').read_text();out=root/'evidence';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 results=[]
 for mobile in [False,True]:
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce');page=c.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');can=page.locator('canvas');page.wait_for_function("document.querySelector('canvas').dataset.marks==='0'");r=can.bounding_box();label='portrait' if mobile else 'desktop';page.screenshot(path=out/f'{label}-initial.png')
  x=r['x']+r['width']*.43;y=r['y']+r['height']*.38
  if mobile:
   ses=c.new_cdp_session(page);ses.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   for i in range(1,16):ses.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+i*r['width']*.008,'y':y+i*r['height']*.018}]})
   ses.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});ses.detach()
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+r['width']*.12,y+r['height']*.27,steps=15);page.mouse.up();can.focus();page.keyboard.press('ArrowRight');page.keyboard.press('Enter');page.keyboard.press('Tab')
  marks=int(can.get_attribute('data-marks'));assert marks>10;page.screenshot(path=out/f'{label}-marked.png');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');
  page.locator('#turn').click();start=time.monotonic();page.wait_for_function("+document.querySelector('canvas').dataset.phase>.24",timeout=60000);page.locator('#turn').click();page.screenshot(path=out/f'{label}-quarter.png');assert int(can.get_attribute('data-marks'))==marks
  if not mobile:
   page.locator('#turn').click();page.wait_for_function("+document.querySelector('canvas').dataset.phase>.97",timeout=90000);page.locator('#turn').click();page.screenshot(path=out/'desktop-return.png')
  page.locator('#renew').click();assert int(can.get_attribute('data-marks'))==0;assert not errors and not http,(errors,http);results.append({'viewport':label,'marks':marks,'turned':True,'renewed':True,'wallSeconds':round(time.monotonic()-start,2),'errors':errors,'http':http});c.close()
 b.close();(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

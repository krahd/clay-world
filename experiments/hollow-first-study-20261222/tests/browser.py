from playwright.sync_api import sync_playwright
from pathlib import Path
import json, sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for mobile in [False,True]:
  ctx=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce',device_scale_factor=1)
  page=ctx.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');host=page.locator('#object');page.wait_for_function("document.querySelector('#object').dataset.openPixels==='0'");assert page.locator('#still').get_attribute('aria-pressed')=='true';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');label='portrait' if mobile else 'desktop';page.screenshot(path=out/f'{label}-closed.png');r=host.bounding_box();x=r['x']+r['width']*.49;y=r['y']+r['height']*.48
  if mobile:
   session=ctx.new_cdp_session(page);session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
  else:page.mouse.move(x,y);page.mouse.down()
  page.wait_for_function("+document.querySelector('#object').dataset.opening>.85",timeout=12000);page.screenshot(path=out/f'{label}-open.png');opening=int(host.get_attribute('data-open-pixels'));assert opening>7000
  if mobile:session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+r['width']*.20,'y':y-r['height']*.12}]})
  else:page.mouse.move(x+r['width']*.20,y-r['height']*.12,steps=12)
  page.wait_for_timeout(600);page.screenshot(path=out/f'{label}-moved.png')
  if mobile:session.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});session.detach()
  else:page.mouse.up()
  page.wait_for_function("+document.querySelector('#object').dataset.opening<.04",timeout=12000)
  page.locator('#reset').click();page.wait_for_function("document.querySelector('#object').dataset.openPixels==='0'")
  if not mobile:
   host.focus();page.keyboard.press('ArrowRight');page.keyboard.press('Space');page.wait_for_function("+document.querySelector('#object').dataset.opening>.85",timeout=12000)
   assert float(host.get_attribute('data-time'))==0;page.screenshot(path=out/'keyboard-still.png');page.locator('#still').click();host.focus();page.keyboard.press('Space');page.wait_for_function("+document.querySelector('#object').dataset.opening>.85&&+document.querySelector('#object').dataset.time>1.5",timeout=12000);page.screenshot(path=out/'keyboard-moving.png');page.keyboard.press('Escape');page.wait_for_function("+document.querySelector('#object').dataset.opening<.04",timeout=12000)
  assert not errors and not http,(errors,http);results.append({'viewport':label,'openPixels':opening,'cancelled':True,'offline':True,'errors':errors,'http':http});ctx.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 results=[]
 for mobile in [False,True]:
  ctx=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce')
  page=ctx.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load',timeout=15000);host=page.locator('#surface');page.wait_for_function("document.querySelector('#surface').dataset.marks==='0'",timeout=15000)
  assert page.locator('#still').get_attribute('aria-pressed')=='true';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  label='portrait' if mobile else 'desktop';page.screenshot(path=out/f'{label}-initial.png')
  r=host.bounding_box();x=r['x']+r['width']*.24;y=r['y']+r['height']*.6
  if mobile:
   page.touchscreen.tap(x,y)
   session=ctx.new_cdp_session(page);session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x+20,'y':y-15}]})
   for i in range(1,13):session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+20+i*7,'y':y-15-i*3}]})
   session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});session.detach()
  else:
   page.mouse.move(x,y);page.mouse.down()
   for i in range(1,35):
    import math
    page.mouse.move(x+r['width']*.51*i/34,y-r['height']*.23*math.sin(i/34*math.pi))
   page.mouse.up()
   host.focus();page.keyboard.press('ArrowRight');page.keyboard.press('Enter');page.keyboard.press('Tab')
  marks=int(host.get_attribute('data-marks'));assert marks>=12
  page.screenshot(path=out/f'{label}-inscribed.png');initial=float(host.get_attribute('data-time'));page.locator('#still').click();page.wait_for_function(f"+document.querySelector('#surface').dataset.time>{initial+2}",timeout=15000);page.locator('#still').click();page.screenshot(path=out/f'{label}-living.png')
  mode=host.get_attribute('data-renderer');page.locator('#renew').click();assert host.get_attribute('data-marks')=='0';assert host.get_attribute('data-time')=='0.000';assert not errors and not http,(errors,http)
  results.append({'viewport':label,'renderer':mode,'marks':marks,'simulationAdvanced':True,'renew':True,'errors':errors,'http':http});ctx.close()
 b.close();(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

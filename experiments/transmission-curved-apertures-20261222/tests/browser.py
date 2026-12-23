from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys, math
root=Path(__file__).resolve().parents[1]; html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 report=[]
 for mobile in [False,True]:
  ctx=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce')
  page=ctx.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load',timeout=20000);host=page.locator('#surface');page.wait_for_function("document.querySelector('#surface').dataset.renderer",timeout=20000)
  label='portrait' if mobile else 'desktop';assert page.locator('#still').get_attribute('aria-pressed')=='true';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path=out/f'{label}-initial.png');r=host.bounding_box();x=r['x']+r['width']*.35;y=r['y']+r['height']*.5
  a=float(host.get_attribute('data-front'))
  if mobile:
   session=ctx.new_cdp_session(page);session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+r['width']*.22,'y':y}]});session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});session.detach()
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+r['width']*.22,y,steps=5);page.mouse.up()
  page.wait_for_function(f"Math.abs(+document.querySelector('#surface').dataset.front-{a})>.7")
  a1=float(host.get_attribute('data-front'));assert abs(a1-a-1.1)<.08,(a,a1)
  page.screenshot(path=out/f'{label}-turned.png')
  host.focus();page.keyboard.press('ArrowRight');assert abs(float(host.get_attribute('data-front'))-a1-.075)<.001
  r0=float(host.get_attribute('data-rear'));page.locator('#still').click();page.wait_for_function(f"+document.querySelector('#surface').dataset.rear>{r0+.02}",timeout=12000);page.locator('#still').click();page.screenshot(path=out/f'{label}-moving.png');assert page.locator('#still').get_attribute('aria-pressed')=='true'
  mode=host.get_attribute('data-renderer');page.locator('#renew').click();assert float(host.get_attribute('data-front'))==.16;assert float(host.get_attribute('data-rear'))==0;assert not errors and not http,(errors,http)
  report.append({'viewport':label,'renderer':mode,'drag_angle':a1-a,'keyboard':True,'autonomous_rear':True,'return':True,'errors':errors,'http':http});ctx.close()
 b.close();(out/'browser.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

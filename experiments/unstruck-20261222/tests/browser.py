from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for mobile in [False,True]:
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce');page=c.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');host=page.locator('#stage');page.wait_for_function('document.querySelector("#stage").dataset.time!==undefined');name='portrait' if mobile else 'desktop';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=out/f'{name}-still.png');page.locator('#pause').click();page.wait_for_function('+document.querySelector("#stage").dataset.time>1.2');page.locator('#sound').click();assert page.locator('#sound').get_attribute('aria-pressed')=='true';r=host.bounding_box();x=r['x']+r['width']*.30;y=r['y']+r['height']*.5
  if mobile:
   cdp=c.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held)[0]');page.wait_for_timeout(1200);page.screenshot(path=out/f'{name}-held.png');cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held).every(x=>!x)');cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1},{'x':r['x']+r['width']*.7,'y':y,'id':2}]});page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held).every(x=>x)');cdp.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held).every(x=>!x)');cdp.detach()
  else:
   page.mouse.move(x,y);page.mouse.down();page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held)[0]');page.wait_for_timeout(1200);page.screenshot(path=out/f'{name}-held.png');page.mouse.up();page.locator('#right').focus();page.keyboard.down('Space');page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held)[1]');page.keyboard.up('Space')
  page.wait_for_function('JSON.parse(document.querySelector("#stage").dataset.held).every(x=>!x)');page.wait_for_timeout(1300);page.screenshot(path=out/f'{name}-released.png');page.locator('#pause').click();page.locator('#sound').click();page.locator('#reset').click();assert host.get_attribute('data-time')=='0.000';assert not errors and not http,(errors,http);results.append(dict(viewport=name,renderer=host.get_attribute('data-renderer'),mouse_or_touch=True,sound_toggle=True,release=True,reset=True,errors=errors,requests=http));c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

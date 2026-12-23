from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results={}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':830})),('mobile',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  context=browser.new_context(offline=True,reduced_motion='reduce',**opts);page=context.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load');page.wait_for_function("document.querySelector('#plate').naturalWidth===1100 && document.querySelector('canvas').dataset.playing==='false'");page.screenshot(path=str(out/f'{name}-initial.png'))
  stage=page.locator('#stage');b=stage.bounding_box();x=b['x']+b['width']*.5+b['width']*.42;y=b['y']+b['height']*.5
  if name=='mobile':page.touchscreen.tap(x,y)
  else:page.mouse.click(x,y)
  page.wait_for_function("Number(document.querySelector('canvas').dataset.radius)>.82");page.locator('#radius').focus();page.keyboard.press('ArrowLeft');page.wait_for_function("Number(document.querySelector('canvas').dataset.radius)<.84")
  page.locator('#listen').click();page.wait_for_function("document.querySelector('canvas').dataset.playing==='true'");page.wait_for_function("document.querySelector('canvas').audioLevel>.002",timeout=5000);peak=page.evaluate("document.querySelector('canvas').audioLevel");page.screenshot(path=str(out/f'{name}-reading.png'))
  page.locator('#reverse').click();page.wait_for_function("document.querySelector('canvas').dataset.playing==='true' && document.querySelector('canvas').dataset.direction==='-1'");a=float(page.locator('canvas').get_attribute('data-phase'));page.wait_for_timeout(750);z=float(page.locator('canvas').get_attribute('data-phase'));assert z<a-.025,(a,z)
  page.locator('#listen').click();page.wait_for_function("document.querySelector('canvas').dataset.playing==='false'");phase=page.locator('canvas').get_attribute('data-phase');page.wait_for_timeout(300);assert page.locator('canvas').get_attribute('data-phase')==phase;assert page.evaluate("document.querySelector('canvas').audioLevel")<.0001;assert not errors and not requests,(errors,requests)
  results[name]={'audioLevelRMS':peak,'reverse_delta':z-a,'phase_stable_on_pause':True,'silent_after_pause':True,'errors':errors,'requests':requests};context.close()
 browser.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

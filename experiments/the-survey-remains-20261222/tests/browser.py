from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results={}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':830})),('mobile',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  context=browser.new_context(offline=True,reduced_motion='reduce',**opts);page=context.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load');page.wait_for_function("document.querySelector('canvas').dataset.progress==='0.00000'");page.screenshot(path=str(out/f'{name}-initial.png'))
  slider=page.locator('#position');slider.focus();page.keyboard.press('End');page.wait_for_function("document.querySelector('canvas').dataset.progress==='1.00000'");page.screenshot(path=str(out/f'{name}-final.png'))
  if name=='mobile':
   box=slider.bounding_box();page.touchscreen.tap(box['x']+box['width']*.48,box['y']+box['height']/2)
  else:
   box=slider.bounding_box();page.mouse.click(box['x']+box['width']*.48,box['y']+box['height']/2)
  page.wait_for_function("Number(document.querySelector('canvas').dataset.progress)>.35 && Number(document.querySelector('canvas').dataset.progress)<.6");page.screenshot(path=str(out/f'{name}-middle.png'))
  start=float(page.locator('canvas').get_attribute('data-progress'));page.locator('#play').click();page.wait_for_timeout(1900);page.locator('#play').click();end=float(page.locator('canvas').get_attribute('data-progress'));assert end>start+.008,(start,end);assert not errors and not requests,(errors,requests)
  slider.focus();page.keyboard.press('End');assert page.locator('#play').inner_text()=='Replay';page.locator('#play').click();page.wait_for_function("Number(document.querySelector('canvas').dataset.progress)<.02");page.locator('#play').click();results[name]={'start':start,'after_play':end,'errors':errors,'requests':requests,'replay':True};context.close()
 browser.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

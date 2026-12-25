from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for name,w,h,touch in [('desktop',1440,900,False),('portrait',390,844,True),('narrow',320,640,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion='reduce');errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
  canvas=page.locator('canvas');slider=page.get_by_role('slider');assert canvas.get_attribute('data-angle')=='42';first=canvas.evaluate('c=>c.toDataURL()');page.screenshot(path=str(out/f'{name}-middle.png'))
  if touch:
   box=slider.bounding_box();page.touchscreen.tap(box['x']+3,box['y']+box['height']/2);assert int(canvas.get_attribute('data-angle'))<10
  else:
   slider.focus();slider.press('Home');assert canvas.get_attribute('data-angle')=='0'
  slider.press('Home');assert canvas.get_attribute('data-angle')=='0';assert canvas.evaluate('c=>c.toDataURL()')!=first;page.screenshot(path=str(out/f'{name}-bird.png'))
  slider.press('End');assert canvas.get_attribute('data-angle')=='90';page.screenshot(path=str(out/f'{name}-chair.png'))
  page.get_by_role('button',name='Return').click();assert canvas.get_attribute('data-angle')=='42';assert canvas.evaluate('c=>c.toDataURL()')==first
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors and not requests,(errors,requests)
  print(name,'interaction, two endpoints, reset, no horizontal overflow or external requests',flush=True);page.close()
 b.close()

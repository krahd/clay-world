from pathlib import Path
import sys,time,hashlib
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for name,w,h,touch in [('desktop',1440,900,False),('portrait',390,844,True),('narrow',320,640,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion='reduce');errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
  button=page.get_by_role('button',name='Resume movement');assert button.is_visible();assert page.locator('canvas').get_attribute('data-time')=='0.000';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+2');
  first=page.locator('canvas').evaluate('c=>c.toDataURL()');page.screenshot(path=str(out/f'{name}-start.png'))
  if touch:button.tap()
  else:button.focus();button.press('Space')
  page.wait_for_function('Number(document.getElementById("art").dataset.time)>1.2',timeout=20000)
  stop=page.get_by_role('button',name='Pause movement');stop.click();state=page.locator('canvas').get_attribute('data-time');changed=page.locator('canvas').evaluate('c=>c.toDataURL()');assert changed!=first;page.wait_for_timeout(250);assert page.locator('canvas').get_attribute('data-time')==state
  for t in ([22,43,65,86] if name=='desktop' else [65]):
   page.evaluate(f't={t};draw()');page.screenshot(path=str(out/f'{name}-{t}.png'))
  if name=='desktop':assert page.locator('canvas').evaluate('c=>c.toDataURL()')==first
  assert not errors and not requests,(errors,requests)
  print(f'{name}: reduced-motion start, actual playback to {state}s, pause, sampled frames, no overflow, network, or JS errors')
  page.close()
 b.close()

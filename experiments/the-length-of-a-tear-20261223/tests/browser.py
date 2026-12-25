from pathlib import Path
import sys,time
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for name,w,h,touch in [('desktop',1440,900,False),('portrait',390,844,True),('narrow',320,640,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion='reduce');errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
  button=page.get_by_role('button',name='Resume movement');assert button.is_visible();assert page.locator('canvas').get_attribute('data-time')=='0.000';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2');first=page.locator('canvas').evaluate('c=>c.toDataURL()');page.screenshot(path=str(out/f'{name}-start.png'))
  if touch:button.tap()
  else:button.focus();button.press('Space')
  page.wait_for_function('Number(document.getElementById("art").dataset.time)>2',timeout=20000);page.get_by_role('button',name='Pause movement').click();state=page.locator('canvas').get_attribute('data-time');page.wait_for_timeout(250);assert page.locator('canvas').get_attribute('data-time')==state
  for t in ([24,42,58,76] if name=='desktop' else [76]):
   page.evaluate(f't={t};draw();sync()');page.screenshot(path=str(out/f'{name}-{t}.png'))
  assert page.locator('canvas').evaluate('c=>c.toDataURL()')!=first
  page.get_by_role('button',name='Begin again').click();page.get_by_role('button',name='Pause movement').click();assert float(page.locator('canvas').get_attribute('data-time'))<2
  assert not errors and not requests,(errors,requests);print(name,'reduced-motion, real start/pause, sampled states, replay, no overflow, requests or errors',flush=True);page.close()
 if '--full' in sys.argv:
  page=b.new_page(viewport={'width':1440,'height':900});errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));start=time.monotonic();page.set_content(html);page.get_by_role('button',name='Begin again').wait_for(timeout=105000);elapsed=time.monotonic()-start;frames=int(page.locator('canvas').get_attribute('data-frames'));assert 74<=elapsed<=105 and float(page.locator('canvas').get_attribute('data-time'))==76;assert not errors and not requests;page.screenshot(path=str(out/'full-ending.png'));print(f'full ordinary-time: {elapsed:.2f}s, {frames} frames, {frames/elapsed:.2f} fps, no external requests or errors',flush=True);page.close()
 b.close()

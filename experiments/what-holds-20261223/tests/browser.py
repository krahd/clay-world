from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for name,w,h,touch in [('desktop',960,800,False),('portrait',390,844,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion='reduce');errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
  assert page.evaluate('artTest.state().time')==0
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2')
  if touch: page.get_by_role('button',name='Begin').tap()
  else: page.get_by_role('button',name='Begin').press('Space')
  page.wait_for_function('artTest.state().time>.5',timeout=20000);page.get_by_role('button',name='Pause').click();t=page.evaluate('artTest.state().time');page.wait_for_timeout(200);assert page.evaluate('artTest.state().time')==t
  page.evaluate('artTest.seek(38)');assert page.get_by_role('button',name='Replay').is_visible();page.screenshot(path=str(out/f'{name}-ending.png'),timeout=15000);assert not errors and not requests,(errors,requests);print(name,'passed',flush=True);page.close()
 b.close()

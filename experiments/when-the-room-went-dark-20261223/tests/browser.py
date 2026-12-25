from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]);evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(1440,900),(390,844),(320,640)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',is_mobile=w<500,has_touch=w<500)
  errors=[]; requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html.read_text());page.wait_for_timeout(150)
  assert page.locator('button').inner_text()=='Play';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');
  if w==1440:
   for t in [0,34,36,48,59,67,76,92]:
    page.evaluate('(x)=>render(x)',t);page.screenshot(path=str(evidence/f'{w}-{t}.png'))
  else:
   for t in [0,36,67,92]:
    page.evaluate('(x)=>render(x)',t);page.screenshot(path=str(evidence/f'{w}-{t}.png'))
  page.locator('button').click();page.wait_for_timeout(250);assert page.locator('button').inner_text()=='Pause';page.locator('button').click();assert page.locator('button').inner_text()=='Play'
  page.evaluate('t=92;playing=false;updateLabel()');assert page.locator('button').inner_text()=='Replay';page.locator('button').click();assert page.locator('button').inner_text()=='Pause';assert page.evaluate('t<2');assert not errors,errors;assert all(x.startswith('file:') for x in requests),requests;page.close()
 b.close()
print('3 browser sizes; reduced motion, play, pause, replay, in-memory rendering; sampled composition captures; no network/errors/overflow')

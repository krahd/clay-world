import sys,pathlib
from playwright.sync_api import sync_playwright
p=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as a:
 b=a.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,640)]:
  page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(p.read_text(),wait_until="domcontentloaded");page.wait_for_function('document.querySelector("audio").readyState >= 1',timeout=20000)
  assert page.evaluate('Math.abs(document.querySelector("audio").duration-84)<.02')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path=str(out/f'{w}.png'));page.evaluate('document.querySelector("audio").play()');page.wait_for_function('document.querySelector("audio").currentTime>.25');page.evaluate('document.querySelector("audio").currentTime=83.35');page.wait_for_function('document.querySelector("audio").ended',timeout=10000)
  assert not errors and not requests,(errors,requests)
  print(w,'duration decoded, playback start/seek/natural ending, no overflow/network/errors');page.close()
 b.close()

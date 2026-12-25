from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--mute-audio'])
 print('Chromium',b.version)
 for w,h,scheme in [(1440,900,'light'),(390,844,'light'),(320,640,'light'),(844,390,'light'),(390,844,'dark')]:
  c=b.new_context(viewport={'width':w,'height':h},color_scheme=scheme,offline=True); page=c.new_page();errs=[]; req=[]
  page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if not r.url.startswith('data:') else None)
  page.set_content(html,wait_until='domcontentloaded');page.wait_for_function('document.querySelector("audio").readyState>=1',timeout=15000)
  assert abs(page.locator('audio').evaluate('(a)=>a.duration')-186)<.2
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');assert page.locator('audio').is_visible()
  page.screenshot(path=str(out/f'{w}x{h}-{scheme}.png'))
  page.locator('audio').evaluate('(a)=>a.play()');page.wait_for_function('document.querySelector("audio").currentTime>.2');page.locator('audio').evaluate('(a)=>{a.pause();a.currentTime=105;}');page.wait_for_function('Math.abs(document.querySelector("audio").currentTime-105)<.1');assert not errs and not req
  print('PASS',w,h,scheme,'metadata playback progression, seek, offline, layout');c.close()
 b.close()

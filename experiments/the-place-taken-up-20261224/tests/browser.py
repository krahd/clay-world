from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for width,height in [(1440,900),(390,844),(320,640),(844,390)]:
        page=b.new_page(viewport={'width':width,'height':height},has_touch=width<900,is_mobile=width<900)
        errors=[]; external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None)
        page.set_content(html.read_text(),wait_until='domcontentloaded'); page.wait_for_function('document.querySelector("audio").readyState>=1')
        assert page.locator('audio').evaluate('(a)=>a.duration')==48
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate('document.querySelector("audio").paused')
        page.locator('audio').evaluate('(a)=>a.play()'); page.wait_for_function('document.querySelector("audio").currentTime>.15')
        page.locator('audio').evaluate('(a)=>{a.pause();a.currentTime=47.8}')
        page.locator('audio').evaluate('(a)=>a.play()'); page.wait_for_function('document.querySelector("audio").ended')
        page.screenshot(path=str(evidence/f'{width}x{height}.png'))
        assert not errors and not external,(errors,external)
        page.close(); print(width,height,'decode, script-started playback, seek/end, layout passed')
    b.close()

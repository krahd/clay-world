from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
path=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,zoom in [(1440,900,1),(390,844,1),(320,568,1),(1024,768,2),(320,568,2)]:
        context=browser.new_context(viewport={'width':w,'height':h},offline=True)
        page=context.new_page(); errors=[]; req=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:req.append(r.url))
        page.set_content(path.read_text(encoding="utf-8"));page.evaluate('(z)=>document.documentElement.style.fontSize=(16*z)+"px"',zoom)
        assert page.locator('h1').inner_text()=='La talla'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        last=page.locator('article p').last; page.evaluate('scrollTo(0,document.documentElement.scrollHeight)'); assert last.is_visible()
        assert page.evaluate('()=>{let r=document.querySelector("article p:last-child").getBoundingClientRect();return r.bottom<=innerHeight+1 && r.bottom>0}')
        assert not errors and not req
        if w==1440: page.evaluate('scrollTo(0,0)');page.screenshot(path=str(evidence/'reading.png'))
        print(f'PASS {w}x{h}, root scale {zoom}, last paragraph reachable, offline/no errors')
        context.close()
    browser.close()

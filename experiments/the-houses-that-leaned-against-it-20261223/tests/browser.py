from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    for name,w,h in [('desktop',1440,900),('portrait',390,844),('narrow',320,640)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',offline=True)
        page=ctx.new_page(); errors=[]; requests=[]
        page.on('pageerror',lambda e: errors.append(str(e))); page.on('request',lambda r: requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html,wait_until='load'); page.locator('img').evaluate('(i)=>i.decode()')
        assert page.locator('img').evaluate('(i)=>[i.naturalWidth,i.naturalHeight]')==[1060,1010]
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('figcaption').inner_text()=='The houses that leaned against it'
        assert not errors and not requests,(errors,requests)
        page.screenshot(path=str(out/f'{name}.png'),full_page=True); print('PASS',name,'decoded, no overflow, errors or external HTTP'); ctx.close()
    browser.close()

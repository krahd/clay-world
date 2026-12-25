from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    for w,h,mobile in [(1440,900,False),(390,844,True),(320,640,True)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=mobile,is_mobile=mobile,device_scale_factor=1)
        errors=[]; network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html.read_text(encoding='utf-8'));page.locator('img').evaluate('(img)=>img.decode()')
        assert page.locator('img').evaluate('(i)=>i.naturalWidth===1800&&i.naturalHeight===1278')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('figure').evaluate('(e)=>e.getBoundingClientRect().width>0')
        assert not errors and not network,(errors,network)
        page.screenshot(path=str(evidence/f'{w}.png'));page.close();print(w,'passed')
    b.close()

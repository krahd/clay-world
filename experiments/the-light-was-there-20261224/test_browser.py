from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
html=Path(sys.argv[1]).read_text()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(1024,768),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},offline=True)
        errors=[]; requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url) if not r.url.startswith('data:') else None)
        page.set_content(html,wait_until='load')
        assert page.locator('img').count()==2
        assert page.evaluate('Promise.all([...document.images].map(async i=>{await i.decode();return i.naturalWidth===960&&i.naturalHeight===1200})).then(a=>a.every(Boolean))')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        a,b=[page.locator('img').nth(i).bounding_box() for i in range(2)]
        assert a and b and a['width']>0 and b['width']>0
        if w<=620 and h>w: assert b['y']>=a['y']+a['height']
        else: assert abs(a['y']-b['y'])<2 and b['x']>=a['x']+a['width']
        page.screenshot(path=str(out/f'{w}x{h}.png'),full_page=True)
        page.locator('summary').focus();page.keyboard.press('Enter');assert page.locator('details').get_attribute('open') is not None
        assert not errors and not requests,(errors,requests)
        page.close();print(f'PASS {w}x{h}')
    browser.close()

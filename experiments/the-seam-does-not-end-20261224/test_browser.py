from pathlib import Path
import sys,base64
from playwright.sync_api import sync_playwright
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(1024,768),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,accept_downloads=True)
        errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(Path(sys.argv[1]).read_text());page.wait_for_function('Array.from(document.images).every(x=>x.complete && x.naturalWidth>0)')
        assert page.locator('#one').evaluate('(e)=>e.naturalWidth')==1848
        assert page.locator('#two').evaluate('(e)=>e.naturalWidth')==1848
        assert page.locator('#one').get_attribute('src')!=page.locator('#two').get_attribute('src')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        a=page.locator('#one').bounding_box();b=page.locator('#two').bounding_box()
        assert (b['y']>a['y'] if w<=760 else b['x']>a['x'])
        page.screenshot(path=str(out/f'{w}x{h}.png'),full_page=True)
        page.locator('summary').focus();page.keyboard.press('Enter');assert page.locator('#draft').is_visible()
        assert page.locator('#draft').evaluate('(e)=>e.naturalWidth')==352
        with page.expect_download() as dl:page.locator('a[download]').click()
        assert dl.value.suggested_filename=='the-seam-does-not-end-drawdown.png'
        assert Path(dl.value.path()).read_bytes()==base64.b64decode(page.locator('#draft').get_attribute('src').split(',',1)[1])
        assert not errors and not external,(errors,external)
        page.close();print(w,h,'PASS')
    browser.close()

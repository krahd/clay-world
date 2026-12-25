from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
source=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},has_touch=w<900)
        errors=[]; external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(source.read_text()); page.locator('h1').wait_for()
        assert page.locator('article p').count()==13
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('article p').last.inner_text().endswith('shelves.\u2019')
        page.screenshot(path=str(evidence/f'{w}x{h}-opening.png'))
        page.locator('article p').last.scroll_into_view_if_needed()
        page.screenshot(path=str(evidence/f'{w}x{h}-ending.png'))
        assert not errors and not external
        page.close(); print(w,h,'passed')
    browser.close()

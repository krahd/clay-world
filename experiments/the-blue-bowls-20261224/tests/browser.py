from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(encoding='utf-8'); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
source=(Path(__file__).resolve().parents[1]/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500,device_scale_factor=1)
        errors=[]; requests=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r: requests.append(r.url))
        page.set_content(html)
        assert page.locator('article p').all_text_contents()==source
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('h1').is_visible()
        page.screenshot(path=str(out/f'{w}-opening.png'))
        page.locator('p').last.scroll_into_view_if_needed()
        assert page.locator('p').last.evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}')
        page.screenshot(path=str(out/f'{w}-ending.png'))
        assert not errors and not requests,(errors,requests)
        print(w,h,'passed'); page.close()
    browser.close()

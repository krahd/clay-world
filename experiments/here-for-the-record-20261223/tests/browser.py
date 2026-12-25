from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640)]:
        page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<700,has_touch=w<700)
        errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url))
        page.set_content(html,wait_until='load')
        assert page.locator('main section').count()==6
        assert page.locator('.narrative p').count()==12
        assert page.locator('dd[lang=es]').count()==7
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('section').last.locator('.narrative').inner_text().endswith('I moved the envelope out of the light.')
        page.screenshot(path=str(out/f'{w}-opening.png'))
        page.locator('section').nth(4).scroll_into_view_if_needed();page.screenshot(path=str(out/f'{w}-fifth.png'))
        page.locator('footer').scroll_into_view_if_needed();page.screenshot(path=str(out/f'{w}-ending.png'))
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: all six sections, bilingual language attributes, ending, no overflow or external requests')
        page.close()
    b.close()

from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<700,has_touch=w<700)
        errors=[];requests=[];page.on('pageerror',lambda x:errors.append(str(x)));page.on('request',lambda x:requests.append(x.url))
        page.set_content(src)
        for mode in ['both','one','two']:
            page.locator(f'input[value={mode}]').check()
            assert page.locator('article.one:visible').count()==(0 if mode=='two' else 4)
            assert page.locator('article.two:visible').count()==(0 if mode=='one' else 4)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
            page.locator('footer').scroll_into_view_if_needed();assert page.locator('footer').is_visible()
        page.locator('input[value=both]').check();page.evaluate('scrollTo(0,0)');page.screenshot(path=str(out/f'{w}-opening.png'))
        page.locator('#cue-3').scroll_into_view_if_needed();page.screenshot(path=str(out/f'{w}-cue3.png'))
        page.locator('summary').click();assert page.locator('details').get_attribute('open') is not None
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: three reading modes, notes, ending, no overflow/requests/errors')
        page.close()
    browser.close()

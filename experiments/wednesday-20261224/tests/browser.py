from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
source=Path(sys.argv[1]).read_text(encoding='utf-8'); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},has_touch=w!=1440,is_mobile=w!=1440)
        errors=[]; requests=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:requests.append(r.url))
        page.set_content(source)
        for i,day in enumerate(('monday','wednesday')):
            actual=page.locator('section').nth(i).locator('p').all_text_contents()
            expected=(root/(day+'.txt')).read_text(encoding='utf-8').strip().split('\n\n'); assert actual==expected
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(evidence/f'{w}-opening.png'))
        page.locator('#wednesday').scroll_into_view_if_needed(); page.screenshot(path=str(evidence/f'{w}-wednesday.png'))
        page.locator('p').last.scroll_into_view_if_needed(); assert page.locator('p').last.is_visible(); page.screenshot(path=str(evidence/f'{w}-ending.png'))
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: exact text, no horizontal overflow, ending reachable, no external requests/errors')
        page.close()
    browser.close()

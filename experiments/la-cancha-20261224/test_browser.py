from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
expected=[b.removeprefix('# ') for b in (Path(__file__).parent/'story.txt').read_text().strip().split('\n\n')]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox'])
    for w,h,scheme in [(1440,900,'light'),(1024,768,'light'),(390,844,'light'),(320,640,'light'),(844,390,'light'),(390,844,'dark')]:
        page=browser.new_page(viewport={'width':w,'height':h},color_scheme=scheme)
        errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(html)
        assert page.locator('section h2,section p').all_text_contents()==expected
        assert page.locator('html').get_attribute('lang')=='es'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(out/f'{w}x{h}-{scheme}.png'))
        page.locator('section p').last.scroll_into_view_if_needed()
        assert page.locator('section p').last.is_visible()
        assert not errors and not requests,(errors,requests)
        print(w,h,scheme,'passed')
        page.close()
    print('Chromium',browser.version);browser.close()

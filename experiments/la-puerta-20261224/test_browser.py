from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
page_text=Path(sys.argv[1]).read_text(encoding='utf-8')
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
expected=Path(__file__).with_name('story.txt').read_text(encoding='utf-8').strip().split('\n\n')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,scheme in [(1440,900,'light'),(1024,768,'light'),(390,844,'light'),(320,640,'light'),(844,390,'light'),(390,844,'dark')]:
        ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=scheme,offline=True)
        page=ctx.new_page(); requests=[]; errors=[]
        page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(page_text)
        assert page.locator('p').all_text_contents()==expected
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('html').get_attribute('lang')=='es-UY'
        page.screenshot(path=out/f'{w}x{h}-{scheme}.png')
        page.locator('p').last.scroll_into_view_if_needed()
        assert page.locator('p').last.is_visible()
        assert not requests and not errors
        print(f'{w}x{h} {scheme}: exact text, no overflow, no requests/errors, final paragraph reachable')
        ctx.close()
    browser.close()

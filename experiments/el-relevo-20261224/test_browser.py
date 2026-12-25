from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
pagefile=Path(sys.argv[1]); evidence=Path(sys.argv[2]);evidence.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parent
lines=[l for l in (root/'script.txt').read_text().splitlines() if l.strip()]
expected=[l[1:] if l.startswith('@') else l[1:-1] if l.startswith('[') else l.replace('|',' ',1) for l in lines]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,mode in [(1440,900,'light'),(1024,768,'light'),(390,844,'light'),(320,640,'light'),(844,390,'light'),(390,844,'dark')]:
        ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=mode,offline=True)
        page=ctx.new_page();requests=[];errors=[];page.on('request',lambda req:requests.append(req.url));page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(pagefile.read_text());assert page.locator('p').all_text_contents()==expected
        assert page.locator('html').get_attribute('lang')=='es-UY'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(evidence/f'{w}x{h}-{mode}.png'))
        page.locator('p').last.scroll_into_view_if_needed();assert page.locator('p').last.is_in_viewport() if hasattr(page.locator('p').last,'is_in_viewport') else page.locator('p').last.bounding_box()['y']<h
        assert not requests and not errors
        print(f'PASS {w}x{h} {mode} ({browser.version})');ctx.close()
    browser.close()

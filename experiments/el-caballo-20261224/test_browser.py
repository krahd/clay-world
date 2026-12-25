from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(encoding='utf-8'); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
expected=(Path(__file__).resolve().parent/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,scheme in [(1440,900,'light'),(1024,768,'light'),(390,844,'light'),(320,640,'light'),(844,390,'light'),(390,844,'dark')]:
        name=f'{w}x{h}-{scheme}'; page=browser.new_page(viewport={'width':w,'height':h},color_scheme=scheme,offline=True)
        errors=[]; requests=[]; page.on('pageerror',lambda e: errors.append(str(e))); page.on('request',lambda r: requests.append(r.url))
        page.set_content(html); assert page.locator('article p').all_text_contents()==expected
        assert page.locator('html').get_attribute('lang')=='es'
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        page.screenshot(path=str(out/(name+'.png')))
        page.locator('article p').last.scroll_into_view_if_needed(); assert page.locator('article p').last.evaluate('(e)=>e.getBoundingClientRect().bottom <= innerHeight+1')
        page.screenshot(path=str(out/('ending-'+name+'.png')))
        assert not errors and not requests, (errors,requests)
        print(name,'pass'); page.close()
    browser.close()

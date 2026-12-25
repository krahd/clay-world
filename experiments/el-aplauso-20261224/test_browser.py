from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import sys
source=Path(sys.argv[1]).read_text(); output=Path(sys.argv[2]); output.mkdir(parents=True,exist_ok=True)
expected=Path(__file__).with_name('story.txt').read_text().strip().split('\n\n')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,dark in [(1440,900,False),(1024,768,False),(390,844,False),(320,640,False),(844,390,False),(390,844,True)]:
        c=b.new_context(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light',offline=True)
        page=c.new_page(); errors=[]; requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(source)
        assert page.locator('article p').all_text_contents()==expected
        assert page.locator('html').get_attribute('lang')=='es'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        label=f'{w}x{h}'+('-dark' if dark else '')
        page.screenshot(path=str(output/(label+'.png')))
        page.locator('article p').last.scroll_into_view_if_needed()
        expect(page.locator('article p').last).to_be_in_viewport()
        page.screenshot(path=str(output/('ending-'+label+'.png')))
        assert not errors and not requests,(errors,requests)
        c.close(); print(label,'passed')
    b.close()

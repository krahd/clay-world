from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(encoding='utf-8'); evidence=Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
source=(Path(__file__).resolve().parent/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(1024,768),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h}); errors=[]; requests=[]
        page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:requests.append(r.url))
        page.set_content(html)
        assert page.locator('article p').all_text_contents()==source
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('h1').inner_text()=='The noise'
        page.screenshot(path=str(evidence/f'{w}x{h}.png'))
        page.locator('article p').last.scroll_into_view_if_needed()
        assert page.locator('article p').last.evaluate('(e)=>e.getBoundingClientRect().bottom<=innerHeight+1')
        assert page.locator('span[lang="es"]').filter(has_text="No se lo pude mostrar.").count()==1
        assert page.locator('article p').last.locator('span[lang="es"]').count()==1
        page.screenshot(path=str(evidence/f"ending-{w}x{h}.png"))
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: exact text, no overflow, ending reachable, no requests/errors')
        page.close()
    browser.close()

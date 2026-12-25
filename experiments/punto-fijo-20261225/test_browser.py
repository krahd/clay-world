from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);print('Chromium',b.version)
    for w,h,large in [(1440,900,False),(390,844,False),(320,568,False),(844,390,False),(320,568,True)]:
        c=b.new_context(viewport={'width':w,'height':h},offline=True);pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.set_content(html)
        if large:pg.add_style_tag(content='html{font-size:200%}')
        assert pg.locator('h1').inner_text()=='Punto fijo'
        assert pg.locator('article p').count()>20
        assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth')
        pg.screenshot(path=str(out/f'{w}x{h}-{large}-start.png'))
        pg.keyboard.press('End');pg.wait_for_timeout(250)
        assert pg.locator('article p').last.evaluate('(p)=>p.getBoundingClientRect().bottom <= innerHeight+1')
        assert not errors and not requests,(errors,requests)
        pg.screenshot(path=str(out/f'{w}x{h}-{large}-end.png'))
        print(w,h,large,'PASS')
        c.close()
    b.close()

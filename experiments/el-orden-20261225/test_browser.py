from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,zoom in [(1440,900,100),(1024,768,100),(390,844,100),(390,844,200),(844,390,100)]:
        page=b.new_page(viewport={'width':w,'height':h});errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.context.set_offline(True)
        page.set_content(html);page.add_style_tag(content=f'html{{font-size:{zoom}%}}')
        assert page.locator('svg').count()==2 and page.locator('path').count()==192
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        boxes=page.locator('svg').evaluate_all('(e)=>e.map(x=>x.getBoundingClientRect().toJSON())')
        assert boxes[0]['right']<boxes[1]['left'] and abs(boxes[0]['top']-boxes[1]['top'])<1
        assert all(x['width']>100 and x['height']>100 for x in boxes)
        assert not errors and not requests
        page.screenshot(path=str(out/f'{w}x{h}-{zoom}.png'),full_page=True);page.close();print(w,h,zoom,'pass')
    b.close()

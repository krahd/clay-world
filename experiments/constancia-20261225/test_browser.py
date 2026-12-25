from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    print('Chromium',b.version)
    for w,h,zoom in [(1440,1000,1),(1024,768,1),(390,844,1),(320,640,2)]:
        page=b.new_page(viewport={'width':w,'height':h});errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(html);page.add_style_tag(content=f'html{{font-size:{16*zoom}px}}');page.evaluate('document.fonts.ready')
        result=page.evaluate('''()=>{const a=document.querySelectorAll('.sheet .body');const geom=e=>[...e.querySelectorAll('.kept')].map(s=>[...s.getClientRects()].map(r=>[r.x-e.getBoundingClientRect().x,r.y-e.getBoundingClientRect().y,r.width,r.height]));return {geom:[geom(a[0]),geom(a[1])],overflow:document.documentElement.scrollWidth>innerWidth,hidden:[...a[1].querySelectorAll('.omitted')].every(e=>getComputedStyle(e).visibility==='hidden'),widths:[a[0].clientWidth,a[1].clientWidth]}}''')
        assert result['geom'][0] and result['widths'][0]==result['widths'][1] and result['hidden'] and not result['overflow'],result
        for r,s in zip(result['geom'][0],result['geom'][1]):
            assert len(r)==len(s) and all(abs(x-y)<.1 for u,v in zip(r,s) for x,y in zip(u,v)),(w,r,s)
        assert not errors and not requests,(errors,requests)
        page.screenshot(path=str(dest/f'{w}x{h}-{zoom}.png'),full_page=True)
        print(w,h,zoom,'aligned; offline; no overflow/errors')
        page.close()
    b.close()

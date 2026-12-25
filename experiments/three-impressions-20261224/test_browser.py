from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, shutil
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for w,h in [(1440,900),(1024,768),(390,844),(320,640)]:
        page=b.new_page(viewport={'width':w,'height':h},offline=True);errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(html,wait_until='load')
        data=page.evaluate('''() => ({imgs:[...document.images].map(i=>({x:i.getBoundingClientRect().x,y:i.getBoundingClientRect().y,w:i.getBoundingClientRect().width,n:i.naturalWidth,alt:!!i.alt})), overflow:document.documentElement.scrollWidth-innerWidth})''')
        assert data['overflow']==0 and len(data['imgs'])==3 and all(i['n']==760 and i['alt'] and i['w']>0 for i in data['imgs'])
        if w<=600:assert data['imgs'][0]['y']<data['imgs'][1]['y']<data['imgs'][2]['y']
        else:assert data['imgs'][0]['x']<data['imgs'][1]['x']<data['imgs'][2]['x']
        assert not errors and not requests
        page.screenshot(path=str(out/f'{w}x{h}.png'),full_page=True)
        print(f'PASS {w}x{h} Chromium {b.version} offline in-memory; no overflow, errors or requests')
        page.close()
    b.close()

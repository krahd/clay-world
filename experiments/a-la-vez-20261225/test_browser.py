from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,hashlib
html=Path(sys.argv[1]).read_text();dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    print('Chromium',b.version)
    for w,h,scale in [(1440,900,1),(1024,768,1),(390,844,1),(320,640,2),(844,390,1)]:
        page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',offline=True)
        errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(html);page.evaluate('(s)=>document.documentElement.style.fontSize=(16*s)+"px"',scale)
        assert page.locator('#play').inner_text()=='Reproducir'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        hashes=[]
        for t in [0,34,52,70,108]:
            page.locator('#seek').evaluate('(e,t)=>{e.value=t;e.dispatchEvent(new Event("input"))}',t)
            hashes.append(hashlib.sha256(page.locator('canvas').evaluate('(e)=>e.toDataURL()').encode()).hexdigest())
            if w==1440:page.locator('canvas').screenshot(path=str(dest/f'still-{t}.png'))
        assert len(set(hashes))==5
        assert page.locator('#play').inner_text()=='Repetir'
        page.locator('#play').click();page.wait_for_timeout(350);page.locator('#play').click()
        t=float(page.locator('#seek').input_value());assert 0<t<3,t
        assert page.locator('#play').inner_text()=='Reproducir'
        page.wait_for_timeout(100);assert float(page.locator('#seek').input_value())==t
        assert not errors and not requests,(errors,requests)
        page.screenshot(path=str(dest/f'{w}x{h}-{scale}.png'),full_page=True)
        print(w,h,scale,'pass; seek, five distinct frames, replay, pause, no overflow/network/errors')
        page.close()
    b.close()

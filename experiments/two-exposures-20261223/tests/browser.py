import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h,touch in [(1440,900,False),(390,844,True),(320,640,True)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=touch,has_touch=touch,reduced_motion='reduce'); errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html);page.locator('img').first.evaluate('(e)=>e.decode()');page.locator('img').last.evaluate('(e)=>e.decode()');assert page.locator('img').first.evaluate('(e)=>e.naturalWidth')==960
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/f'{w}-complete.png'),full_page=True)
        play=page.get_by_role('button',name='Repeat exposure');play.click();page.wait_for_timeout(500)
        first=page.locator('#first');second=page.locator('#second');assert first.evaluate('(e)=>e.style.clipPath').startswith('inset(0px')
        assert first.evaluate('(e)=>e.style.clipPath')!=second.evaluate('(e)=>e.style.clipPath')
        page.get_by_role('button',name='Pause exposure').click();f=first.evaluate('(e)=>e.style.clipPath');page.wait_for_timeout(300);assert first.evaluate('(e)=>e.style.clipPath')==f
        page.get_by_role('button',name='Continue exposure').click();page.wait_for_timeout(300);page.get_by_role('button',name='Pause exposure').click();assert first.evaluate('(e)=>e.style.clipPath')!=f
        page.get_by_role('button',name='Show plates').click();assert page.get_by_role('button',name='Repeat exposure').is_visible();assert not errors and not requests
        page.close();print(w,'passed')
    # Terminal transition using a virtual browser clock, not a wall-time playback.
    page=browser.new_page(viewport={'width':1440,'height':900});page.clock.install();page.set_content(html);complete=page.locator('#first').evaluate('(e)=>e.style.clipPath');page.get_by_role('button',name='Repeat exposure').click();page.clock.run_for(100);page.clock.fast_forward(43000);assert page.get_by_role('button',name='Repeat exposure').is_visible();assert page.locator('#first').evaluate('(e)=>e.style.clipPath')==complete;page.close();print('virtual-clock terminal transition passed')
    browser.close()

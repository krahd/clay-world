from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,hashlib
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
html=Path(sys.argv[1]).read_text()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    for w,h in [(1440,900),(1024,768),(390,844),(844,390)]:
        page=b.new_page(viewport={'width':w,'height':h});errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.context.set_offline(True);page.set_content(html,wait_until='load');assert page.locator('#body').is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');
        hashes=[]
        for angle in (0,27,45,63,90):
            page.locator('#seek').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input"));}',angle)
            hashes.append(page.evaluate('document.getElementById("body").toDataURL()'))
            if w==1440:page.locator('.fields').screenshot(path=str(out/f'angle-{angle}.png'))
        assert len(set(hashes))==5
        page.locator('#play').click();page.wait_for_timeout(700);page.locator('#play').click();assert 0<float(page.locator('#seek').input_value())<90;assert not errors and not requests
        page.screenshot(path=str(out/f'{w}x{h}.png'));print(w,h,'passed');page.close()
    b.close()

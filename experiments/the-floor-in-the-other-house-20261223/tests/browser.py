from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
src=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for name,w,h in [('desktop',1440,900),('portrait',390,844),('narrow',320,640)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},offline=True,is_mobile=name!='desktop',has_touch=name!='desktop',device_scale_factor=1)
        page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(src,wait_until='load',timeout=30000)
        sizes=page.locator('img').evaluate_all('(imgs)=>Promise.all(imgs.map(async i=>{await i.decode();return [i.naturalWidth,i.naturalHeight,i.getBoundingClientRect().width]}))')
        assert len(sizes)==2 and all(x[:2]==[1600,1100] and x[2]>0 for x in sizes)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors and not requests
        page.screenshot(path=str(out/(name+'.png')),full_page=True,timeout=30000)
        print(name,sizes,'no overflow, errors or network requests');ctx.close()
    browser.close()

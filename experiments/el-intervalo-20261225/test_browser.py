from pathlib import Path
import sys, math, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
from PIL import Image
src=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
NS={'s':'http://www.w3.org/2000/svg'}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1200,1000),(1024,768),(390,844),(320,568)]:
        c=browser.new_context(viewport={'width':w,'height':h},has_touch=True,offline=True,accept_downloads=True)
        p=c.new_page(); errors=[]; requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.set_content(src)
        assert p.locator('#save').is_disabled(); assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        el=p.locator('#sheet'); r=el.bounding_box(); session=c.new_cdp_session(p)
        def point(i,x,y):return {'x':r['x']+r['width']*x,'y':r['y']+r['height']*y,'id':i,'radiusX':3,'radiusY':3}
        def touch(kind,pts):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':pts})
        touch('touchStart',[point(1,.12,.24)]);touch('touchMove',[point(1,.18,.27)]);assert p.locator('#save').is_disabled()
        touch('touchStart',[point(1,.18,.27),point(2,.82,.74)]);assert p.locator('#save').is_enabled()
        for i in range(1,91):
            t=i/90; a=point(1,.18+.21*t+.10*math.sin(2*math.pi*t),.27+.38*t);b=point(2,.82-.21*t,.74-.38*t+.13*math.sin(2*math.pi*t));touch('touchMove',[a,b])
        touch('touchEnd',[]); assert p.locator('#status').inner_text()=='La hoja queda.'
        if w==1200:el.screenshot(path=str(out/'synthetic-sheet.png'))
        with p.expect_download() as download:p.locator('#save').click()
        f=out/f'{w}-sheet.svg';download.value.save_as(str(f)); lines=ET.parse(f).findall('.//s:line',NS);assert len(lines)>100
        coords=[[float(l.attrib[k]) for k in ('x1','y1','x2','y2')] for l in lines]; assert all(0<=a[0]<=1200 and 0<=a[2]<=1200 and 0<=a[1]<=800 and 0<=a[3]<=800 for a in coords)
        assert abs(coords[0][0]-216)<3 and abs(coords[0][2]-984)<3
        if w==1200:
            im=Image.open(out/'synthetic-sheet.png').convert('RGB'); assert len(im.getcolors(im.width*im.height))>20
        p.on('dialog',lambda d:d.accept());p.locator('#clear').click();assert p.locator('#save').is_disabled()
        el.focus();p.keyboard.down('f');p.keyboard.down('w');p.wait_for_timeout(100);p.keyboard.up('w');assert p.locator('#save').is_disabled()
        p.keyboard.down('Enter');p.keyboard.down('ArrowLeft');p.wait_for_timeout(120);p.keyboard.up('ArrowLeft');assert p.locator('#save').is_enabled()
        p.keyboard.up('Enter');assert p.locator('#status').inner_text()=='Falta el otro punto.'
        before=p.evaluate('marks.length');p.keyboard.down('d');p.wait_for_timeout(120);p.keyboard.up('d');p.keyboard.up('f');assert p.evaluate('marks.length')==before
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: two-contact drawing, {len(lines)} marks, SVG, reset, single-contact exclusion and keyboard release passed',flush=True);c.close()
    browser.close()

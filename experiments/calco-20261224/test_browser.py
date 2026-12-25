from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, hashlib
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
profiles=[(1440,1000,False,1),(1024,768,False,1),(390,844,True,1),(320,640,True,1),(844,390,False,1),(320,640,True,2)]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); print('Chromium',b.version)
    for w,h,touch,zoom in profiles:
        name=f'{w}x{h}-{zoom}'; page=b.new_page(viewport={'width':w,'height':h},offline=True,has_touch=touch,is_mobile=touch,device_scale_factor=1)
        errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith('data:') else None)
        page.set_content(html,wait_until='load');page.wait_for_selector('html[data-ready=true]')
        if zoom==2:page.evaluate("document.documentElement.style.fontSize='200%'")
        # Check overflow and usable canvas bounds.
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
        initial=page.evaluate("document.getElementById('paper').toDataURL()")
        page.evaluate("document.getElementById('elevation').value=12;document.getElementById('elevation').dispatchEvent(new Event('input'))")
        page.wait_for_function("v=>document.getElementById('paper').toDataURL()!==v",arg=initial)
        raking=page.evaluate("document.getElementById('paper').toDataURL()")
        page.screenshot(path=str(out/f'{name}-raking.png'),full_page=True)
        page.evaluate("document.getElementById('angle').value=130;document.getElementById('angle').dispatchEvent(new Event('input'))")
        page.wait_for_function("v=>document.getElementById('paper').toDataURL()!==v",arg=raking)
        page.locator('#reset').click();page.wait_for_function("v=>document.getElementById('paper').toDataURL()===v",arg=initial)
        # Keyboard slider operation.
        page.locator('#elevation').focus();page.keyboard.press('Home');page.wait_for_function("v=>document.getElementById('paper').toDataURL()!==v",arg=initial)
        page.locator('#reset').click();page.wait_for_function("v=>document.getElementById('paper').toDataURL()===v",arg=initial)
        paper=page.locator('#paper');paper.scroll_into_view_if_needed();r=paper.bounding_box()
        x=r['x']+r['width']*.92;y=max(5,min(h-5,r['y']+r['height']*.5))
        if touch:page.touchscreen.tap(x,y)
        else:page.mouse.move(x,y)
        page.wait_for_function("v=>document.getElementById('paper').toDataURL()!==v",arg=initial)
        assert int(page.locator('#elevation').input_value())<60
        page.locator('summary').click();assert 'El mantel de flores' in page.locator('pre').inner_text();assert page.locator('pre').is_visible()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
        assert not errors and not requests,(name,errors,requests)
        print('PASS',name,'light rotation/elevation, reset exact pixels, keyboard, pointer/tap, transcription, no overflow/requests/errors');page.close()
    b.close()

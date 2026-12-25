import sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).resolve(); evidence=Path(sys.argv[2]) if len(sys.argv)>2 else None
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
    for w,h in [(1200,900),(390,844),(320,640)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=w<500); errors=[]; requests=[]
        page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html.read_text()); page.wait_for_function('window.handlingState().ready',timeout=30000)
        can=page.locator('canvas'); orig=can.evaluate('(c)=>c.toDataURL()');
        if evidence: page.screenshot(path=str(evidence/f'{w}-overhead.png'))
        can.focus();
        for i in range(8): page.keyboard.press('ArrowUp')
        page.wait_for_function('window.handlingState().rad===1'); page.wait_for_timeout(100); flat=can.evaluate('(c)=>c.toDataURL()'); assert flat!=orig
        if evidence: page.screenshot(path=str(evidence/f'{w}-keyboard-raking.png'))
        page.get_by_role('button',name='Return light').click(); page.wait_for_timeout(100); assert can.evaluate('(c)=>c.toDataURL()')==orig
        box=can.bounding_box(); page.mouse.move(box['x']+box['width']*.8,box['y']+box['height']*.45); page.mouse.down();page.mouse.move(box['x']+box['width']*.15,box['y']+box['height']*.65);page.mouse.up();page.wait_for_timeout(120)
        assert can.evaluate('(c)=>c.toDataURL()')!=orig
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors and not requests,(errors,requests)
        if evidence: page.screenshot(path=str(evidence/f'{w}-raking.png'))
        if w<500:
            before=can.evaluate('(c)=>c.toDataURL()'); page.touchscreen.tap(box['x']+box['width']*.83,box['y']+box['height']*.35); page.wait_for_timeout(120); assert can.evaluate('(c)=>c.toDataURL()')!=before
        assert not errors and not requests
        print('PASS',w,h,page.evaluate('window.handlingState()'));page.close()
    b.close()

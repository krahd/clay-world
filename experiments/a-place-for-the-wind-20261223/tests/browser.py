from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    for name,w,h in [('desktop',1440,900),('portrait',390,844),('narrow',320,640)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',offline=True,reduced_motion='reduce');page=ctx.new_page();page.set_default_timeout(8000); errors=[];requests=[]
        page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r: requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html,wait_until='load');assert page.evaluate('inspectWind().paused');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');c=page.locator('canvas');box=c.bounding_box();x=box['x']+box['width']*.78;y=box['y']+box['height']*.25
        if name=='desktop':page.mouse.click(x,y)
        else:page.touchscreen.tap(x,y)
        o=page.evaluate('inspectWind().state.offer');assert abs(o['x']-.78)<.02 and abs(o['y']-.25)<.02
        page.get_by_role('button',name='Resume').click();page.wait_for_function('inspectWind().state.t > 2.0',timeout=10000);page.get_by_role('button',name='Pause').click();s=page.evaluate('inspectWind().state');page.wait_for_timeout(180);assert s==page.evaluate('inspectWind().state');page.screenshot(path=str(out/f'{name}-offered.png'),full_page=True)
        if name=='desktop':
            page.get_by_role('button',name='Resume').click();page.wait_for_function('inspectWind().state.offer===null',timeout=18000);page.get_by_role('button',name='Pause').click();page.screenshot(path=str(out/'desktop-released.png'),full_page=True)
        c.focus();c.press('ArrowLeft');c.press('Enter');assert abs(page.evaluate('inspectWind().state.offer.x')-.44)<1e-6;page.get_by_role('button',name='Begin again').click();assert page.evaluate('inspectWind().state.t===0 && inspectWind().state.offer===null');assert not errors and not requests,(errors,requests);print('PASS',name,'touch/pointer, keyboard, reduced motion, playback, pause, reset, no overflow/errors/network');ctx.close()
    browser.close()

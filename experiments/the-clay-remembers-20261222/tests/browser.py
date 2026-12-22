"""Exercise the exact offline build in a normal Chromium browser, including its fallback.
No web-server navigation, network fetches, special graphics overrides or test hooks.
"""
import sys,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    args={'chromium_sandbox':True}
    if os.getenv('CHROMIUM_EXECUTABLE'):args['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
    browser=p.chromium.launch(**args)
    results=[]
    for mobile in (False,True):
        ctx=browser.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},has_touch=mobile,is_mobile=mobile,offline=True,reduced_motion='reduce')
        page=ctx.new_page();errors=[];http=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html,wait_until='load',timeout=12000)
        page.wait_for_function("document.querySelector('#impressions').textContent==='No impressions yet.'",timeout=12000)
        page.wait_for_timeout(300)
        mode='flat' if page.locator('#fallback').is_visible() else 'native'
        assert page.locator('#motion').get_attribute('aria-pressed')=='true'
        assert page.locator('#sound').get_attribute('aria-pressed')=='false'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=out/f'{mode}-initial-{"portrait" if mobile else "desktop"}.png',full_page=True)
        page.locator('#roll').tap() if mobile else page.locator('#roll').focus()
        if not mobile:page.keyboard.press('Enter')
        page.wait_for_function("document.querySelector('#impressions').textContent.startsWith('Impressions:')",timeout=6000)
        first=page.locator('#impressions').text_content();assert first
        page.wait_for_timeout(150)
        if mode=='flat':
            # A physical direct gesture on an actual Canvas2D fallback, without DOM/model injection.
            r=page.locator('#relief').bounding_box(); assert r
            if mobile:page.touchscreen.tap(r['x']+r['width']*.84,r['y']+r['height']*.79)
            else:
                x=r['x']+r['width']*.83;y=r['y']+r['height']*.77
                page.mouse.move(x,y);page.mouse.down();page.mouse.move(x,y-65,steps=8);page.mouse.up()
            assert 'Monster' in page.locator('#status').text_content()
            assert page.locator('#impressions').text_content().startswith('Impressions:')
        else:
            # Native rendering is qualified separately with exact geometry picking.
            if not page.locator('#controls').get_attribute('open'):page.locator('#controls summary').click()
            page.locator('#up2').click()
        page.locator('#undo').click();assert 'impressions stay' in page.locator('#status').text_content()
        assert page.locator('#impressions').text_content().startswith('Impressions:')
        page.locator('#roll-right').tap() if mobile else page.locator('#roll-right').click()
        assert page.locator('#impressions').text_content().startswith('Impressions:')
        page.wait_for_timeout(180)
        page.screenshot(path=out/f'{mode}-after-{"portrait" if mobile else "desktop"}.png',full_page=True)
        assert not errors and not http,(errors,http)
        results.append({'viewport':'portrait' if mobile else 'desktop','mode':mode,'first':first,'last':page.locator('#impressions').text_content(),'directSurfaceGesture':mode=='flat','keyboardPush':not mobile,'touch':mobile,'undo':'retains impressions','httpRequests':http,'pageErrors':errors})
        ctx.close()
    # Fresh normal browser session: direct pearl drag, then actual flowing mode.
    ctx=browser.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce')
    page=ctx.new_page();errors=[];http=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.set_content(html,wait_until='load',timeout=12000);page.wait_for_function("document.querySelector('#impressions').textContent==='No impressions yet.'")
    page.wait_for_timeout(200)
    direct=False
    if page.locator('#fallback').is_visible():
        r=page.locator('#relief').bounding_box();x=r['x']+r['width']*(15+(.02/3.55+1)*610/2)/640;y=r['y']+r['height']*(14+(.7/2.05+1)*332/2)/360
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+95,y,steps=8);page.mouse.up();assert page.locator('#status').text_content()=='The pearl rolls right.';direct=True
    page.locator('#motion').click();assert page.locator('#motion').get_attribute('aria-pressed')=='false';page.locator('#roll').click();page.wait_for_function("document.querySelector('#impressions').textContent.startsWith('Impressions:')",timeout=6000)
    page.locator('#sound').click();page.wait_for_function("['Sound on','Sound unavailable'].includes(document.querySelector('#sound').textContent)");sound=page.locator('#sound').text_content()
    if sound=='Sound on':page.locator('#roll-right').click();page.wait_for_timeout(350);page.locator('#sound').click();assert page.locator('#sound').text_content()=='Sound off'
    assert not http and not errors,(http,errors);results.append({'directPearlDrag':direct,'flowingMode':'passed','soundOptIn':sound,'audioListening':'not tested','httpRequests':http,'pageErrors':errors});ctx.close()
    browser.close()
    (out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

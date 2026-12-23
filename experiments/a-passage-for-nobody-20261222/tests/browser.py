from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    for mobile in (False,True):
        c=browser.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},is_mobile=mobile,has_touch=mobile,offline=True)
        page=c.new_page();errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html,wait_until='load');v=page.locator('#view')
        def wait_frame(i):page.wait_for_function(f"document.getElementById('view').dataset.rendered==='{i}'",timeout=8000)
        wait_frame(0);page.screenshot(path=str(out/f'{"portrait" if mobile else "desktop"}-approach.png'))
        page.locator('#next').click();wait_frame(1);page.locator('#back').click();wait_frame(0)
        page.locator('#depth').fill('35');wait_frame(35)
        page.screenshot(path=str(out/f'{"portrait" if mobile else "desktop"}-interior.png'))
        box=v.bounding_box();x=box['x']+box['width']*.54;y=box['y']+box['height']*.50;end=x+box['width']*.25
        if mobile:
            cdp=c.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else:
            page.mouse.move(x,y);page.mouse.down();page.mouse.move(end,y,steps=8);page.mouse.up()
        page.wait_for_function("+document.getElementById('view').dataset.pan < -.35")
        pan=float(v.get_attribute('data-pan'));page.screenshot(path=str(out/f'{"portrait" if mobile else "desktop"}-look.png'))
        if not mobile:
            v.focus();page.keyboard.press('ArrowRight');wait_frame(36);page.keyboard.press('End');wait_frame(96);page.screenshot(path=str(out/'desktop-return.png'));page.keyboard.press('Home');wait_frame(0)
            page.locator('#play').click();page.wait_for_function("+document.getElementById('depth').value >= 3",timeout=8000);page.locator('#play').click();paused=page.locator('#depth').input_value();page.wait_for_timeout(400);assert page.locator('#depth').input_value()==paused
            page.locator('#depth').fill('93');wait_frame(93);page.locator('#play').click();wait_frame(96);assert page.locator('#play').inner_text()=='Return'
            page.locator('#play').click();wait_frame(0);page.locator('#play').click()
        else:
            page.locator('#depth').fill('96');wait_frame(96);page.screenshot(path=str(out/'portrait-return.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors and not requests,(errors,requests)
        results.append({'mobile':mobile,'pan':pan,'manual_path':True,'errors':errors,'http_requests':requests});c.close()
    c=browser.new_context(viewport={'width':1000,'height':700},offline=True,reduced_motion='reduce');page=c.new_page();page.set_content(html,wait_until='load');page.locator('#play').click();page.wait_for_timeout(400);assert page.locator('#depth').input_value()=='1';results.append({'reduced_motion':True,'one_step_only':True});c.close();browser.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

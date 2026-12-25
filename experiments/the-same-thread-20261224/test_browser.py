from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
from PIL import Image,ImageChops
from io import BytesIO
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390),(667,375)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith('data:') else None)
        page.set_content(html);page.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth===1632)')
        cloth=page.locator('#cloth');turn=page.locator('#turn');page.wait_for_timeout(100);before=cloth.screenshot()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for el in (cloth,turn):
            b=el.bounding_box();assert b['x']>=0 and b['y']>=0 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1,(w,h,b)
        turn.focus();page.keyboard.press('Enter');assert cloth.get_attribute('data-side')=='reverse'
        assert page.locator('#face').get_attribute('aria-hidden')=='true' and page.locator('#reverse').get_attribute('aria-hidden')=='false'
        page.wait_for_timeout(100);after=cloth.screenshot();assert before!=after
        if (w,h) in [(1440,900),(390,844)]:page.screenshot(path=str(out/f'reverse-{w}.png'))
        turn.click();page.wait_for_timeout(100);assert cloth.get_attribute('data-side')=='face'
        restored=cloth.screenshot(); a,b=Image.open(BytesIO(before)).convert('RGB'),Image.open(BytesIO(restored)).convert('RGB')
        assert a.size==b.size and ImageChops.difference(a,b).getbbox() is None
        assert not(errors or external),(errors,external)
        if (w,h) in [(1440,900),(390,844)]:page.screenshot(path=str(out/f'face-{w}.png'))
        page.close();print(w,h,'pass',flush=True)
    page=browser.new_page(viewport={'width':1024,'height':768},reduced_motion='no-preference')
    page.set_content(html);page.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth===1632)')
    cloth=page.locator('#cloth'); turn=page.locator('#turn')
    start=cloth.screenshot();turn.click();page.wait_for_timeout(1000)
    assert cloth.get_attribute('data-side')=='reverse'
    assert page.evaluate("new DOMMatrix(getComputedStyle(document.getElementById('cloth')).transform).m11") < -.99
    end=cloth.screenshot(); assert start!=end
    turn.click();page.wait_for_timeout(1000)
    assert page.evaluate("new DOMMatrix(getComputedStyle(document.getElementById('cloth')).transform).m11") > .99
    a=Image.open(BytesIO(start)).convert('RGB').resize((48,34));b=Image.open(BytesIO(cloth.screenshot())).convert('RGB').resize((48,34))
    from PIL import ImageStat
    assert max(ImageStat.Stat(ImageChops.difference(a,b)).mean)<2
    print('Normal motion endpoints and restored low-frequency image pass',flush=True)
    browser.close()

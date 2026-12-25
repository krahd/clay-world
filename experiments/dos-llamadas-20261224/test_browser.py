from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
pagefile=Path(sys.argv[1]); evidence=Path(sys.argv[2]);evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(1024,768),(390,844),(320,640),(844,390)]:
        context=browser.new_context(viewport={'width':w,'height':h},offline=True)
        page=context.new_page(); errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url))
        page.set_content(pagefile.read_text(encoding='utf-8'))
        assert page.locator('#intro').is_visible()
        page.locator('#play').click();page.wait_for_timeout(250);page.locator('#play').click()
        assert page.locator('#play').inner_text()=='Continuar'
        paused=page.locator('#position').input_value();page.wait_for_timeout(200);assert page.locator('#position').input_value()==paused
        score=page.evaluate('score')
        times=sorted({0,35,95,160,182,*[x for lane in (score["left"],score["right"]) for a,b,_ in lane for x in (a,b)]})
        for sec in times:
            page.locator('#position').evaluate('(el,t)=>{el.value=t;el.dispatchEvent(new Event("input",{bubbles:true}))}',sec)
            for lane in ('left','right'):
                expected=next((text for a,b,text in score[lane] if a<=sec<b),'')
                assert page.locator('#'+lane).inner_text()==expected,(w,h,sec,lane)
                box=page.locator('#'+lane).bounding_box();assert box['x']>=0 and box['x']+box['width']<=w+1 and box['y']>=0 and box['y']+box['height']<=h+1,(w,h,sec,box)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if sec in (35,95,160):page.screenshot(path=str(evidence/f'{w}x{h}-{sec}.png'))
        assert page.locator('#play').inner_text()=='Repetir'
        page.locator('#play').click();page.wait_for_timeout(100);assert float(page.locator('#position').input_value())<1
        page.locator('summary').click();page.wait_for_timeout(100);assert page.locator('#play').inner_text()=='Continuar'
        assert page.locator('#transcript p').count()==41
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('summary').click();page.locator('#restart').click();assert page.locator('#intro').is_visible()
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: all cue boundaries, pause, replay, transcript, bounds, offline OK')
        context.close()
    print('Chromium',browser.version);browser.close()

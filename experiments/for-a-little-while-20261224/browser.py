from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
html=Path(sys.argv[1]).read_text(encoding='utf-8')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500,device_scale_factor=1)
        errs=[];network=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:network.append(r.url) if not r.url.startswith('file:') else None)
        page.set_content(html);assert page.title()=='For a little while we were still'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        canvas=page.locator('canvas');seek=page.locator('#seek');button=page.locator('#play')
        if w in [1440,390]:page.screenshot(path=str(out/f'{w}-poster.png'))
        frames=[]
        for t in [0,8,21,26,31,40,52]:
            seek.evaluate('(el,t)=>{el.value=t;el.dispatchEvent(new Event("input",{bubbles:true}))}',t)
            assert float(seek.input_value())==t
            frames.append(canvas.evaluate('(c)=>c.toDataURL()'))
            if w==1440 and t in [8,26,31,40]:canvas.screenshot(path=str(out/f'frame-{t}.png'))
        assert frames[0]==frames[-1] # intentional fade to same black
        assert len(set(frames[1:-1]))==len(frames[1:-1]) and frames[0] not in frames[1:-1]
        assert button.inner_text()=='Replay';button.click();page.wait_for_timeout(250)
        assert 0<float(seek.input_value())<2
        button.click();stop=float(seek.input_value());page.wait_for_timeout(150);assert float(seek.input_value())==stop
        seek.focus();seek.press('ArrowRight');assert float(seek.input_value())>stop
        page.locator('summary').click();assert page.locator('details').evaluate('(x)=>x.open')
        assert not errs,errs;assert not network,network
        print(w,h,'frames, seek, replay, pause, keyboard, details, no overflow/errors/external requests')
        page.close()
    browser.close()

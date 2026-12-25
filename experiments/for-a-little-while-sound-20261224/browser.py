from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for w,h in [(1440,900),(390,844),(320,640),(844,390),(667,375)]:
        page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500,device_scale_factor=1)
        errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith('data:') else None)
        page.set_content(html);page.wait_for_function('document.querySelector("audio").readyState>=2',timeout=10000)
        assert page.evaluate('document.querySelector("audio").duration')==52
        assert page.evaluate('document.querySelector("audio").paused')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if w>h and h<500:
            assert page.locator('#play').bounding_box()['y']+page.locator('#play').bounding_box()['height']<=h
        seek=page.locator('#seek');btn=page.locator('#play');canvas=page.locator('canvas')
        def position(t):
            seek.evaluate('(el,t)=>{el.value=t;el.dispatchEvent(new Event("input",{bubbles:true}))}',t)
            page.wait_for_function('(t)=>{let a=document.querySelector("audio");return !a.seeking&&Math.abs(a.currentTime-t)<.015}',arg=t)
        frames=[]
        for t in [0,8,26,31,40,52]:
            position(t);frames.append(canvas.evaluate('c=>c.toDataURL()'))
        assert frames[0]==frames[-1] and len(set(frames[1:-1]))==4
        assert btn.inner_text()=='Replay'
        btn.click();page.wait_for_function('document.querySelector("audio").currentTime>.12')
        assert btn.inner_text()=='Pause';btn.click();stop=page.evaluate('document.querySelector("audio").currentTime');page.wait_for_timeout(130);assert page.evaluate('document.querySelector("audio").currentTime')==stop
        position(26);assert abs(float(seek.input_value())-26)<.02
        if w in [1440,844]:page.screenshot(path=str(out/f'sound-{w}x{h}.png'))
        seek.focus();seek.press('ArrowRight');page.wait_for_function('document.querySelector("audio").currentTime>26')
        position(51.7);btn.click();page.wait_for_function('document.querySelector("audio").ended',timeout=4000);assert btn.inner_text()=='Replay'
        assert not errors,errors;assert not requests,requests
        print(w,h,'metadata, frames, seek, pause, replay, keyboard, final 0.3s ended, no external requests/errors')
        page.close()
    b.close()

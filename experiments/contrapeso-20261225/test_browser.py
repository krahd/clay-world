import pathlib,sys
from playwright.sync_api import sync_playwright
html=pathlib.Path(sys.argv[1]).resolve(); evidence=pathlib.Path(sys.argv[2]); evidence.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    print('Chromium',b.version)
    for w,h,dark,scale in [(1280,800,False,1),(390,844,False,1),(320,640,True,1),(320,640,False,2)]:
        c=b.new_context(viewport={'width':w,'height':h},offline=True,color_scheme='dark' if dark else 'light')
        page=c.new_page(); errors=[]; external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:external.append(req.url) if req.url.startswith(('http:','https:')) else None)
        page.set_content(html.read_text()); page.evaluate(f'document.documentElement.style.fontSize="{16*scale}px"')
        page.wait_for_function('document.querySelector("audio").readyState >= 1')
        a=page.locator('audio'); duration=a.evaluate('(a)=>a.duration'); assert abs(duration-156)<.2,duration
        assert a.evaluate('(a)=>a.paused && a.controls')
        page.evaluate('document.querySelector("audio").play()'); page.wait_for_function('document.querySelector("audio").currentTime > 0.15')
        a.evaluate('(a)=>{a.pause();a.currentTime=120}')
        page.wait_for_function('!document.querySelector("audio").seeking')
        assert abs(a.evaluate('(a)=>a.currentTime')-120)<.1
        a.evaluate('(a)=>{a.currentTime=0}')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors and not external,(errors,external)
        page.screenshot(path=str(evidence/f'{w}x{h}-{dark}-{scale}.png'),full_page=True)
        print(w,h,dark,scale,'metadata, playback clock, pause, seek, overflow, offline and errors PASS')
        c.close()
    b.close()

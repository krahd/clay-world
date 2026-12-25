import pathlib,sys,json
from playwright.sync_api import sync_playwright
src=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for w,h,zoom in [(1440,900,False),(390,844,False),(320,568,True),(844,390,False)]:
        context=browser.new_context(viewport={'width':w,'height':h},offline=True)
        page=context.new_page(); errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(src.read_text(),wait_until='load')
        if zoom:page.add_style_tag(content='html{font-size:200%}')
        page.wait_for_function('document.querySelector("video").readyState >= 1',timeout=20000)
        page.evaluate('document.querySelector("video").currentTime=25')
        page.wait_for_function('!document.querySelector("video").seeking && document.querySelector("video").readyState >= 2',timeout=20000)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate('Math.abs(document.querySelector("video").duration-72)<.1')
        assert page.evaluate('document.querySelector("video").controls && document.querySelector("video").playsInline')
        page.screenshot(path=str(out/f'{w}x{h}-{zoom}.png'))
        page.evaluate('document.querySelector("video").play()')
        page.wait_for_function('document.querySelector("video").currentTime>25.2')
        page.evaluate('document.querySelector("video").pause()')
        assert not errors and not requests
        print(w,h,zoom,'seek play pause no overflow errors or requests')
        context.close()
    print('Chromium',browser.version);browser.close()

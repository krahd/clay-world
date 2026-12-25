import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for name,w,h,touch in [('desktop',1280,850,False),('portrait',390,844,True),('narrow',320,640,True)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=touch,has_touch=touch,device_scale_factor=1)
        errors=[]; external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(src,wait_until='domcontentloaded',timeout=45000)
        page.wait_for_function('document.querySelector("audio").readyState >= 2',timeout=45000)
        info=page.evaluate('''async()=>{const a=document.querySelector('audio');const r=await fetch(a.src);const b=await r.arrayBuffer();const ac=new AudioContext();const decoded=await ac.decodeAudioData(b);const result={duration:a.duration,decoded:decoded.duration,channels:decoded.numberOfChannels,sampleRate:decoded.sampleRate};await ac.close();return result}''')
        assert abs(info['duration']-74.12)<.03 and abs(info['decoded']-74.12)<.03 and info['channels']==2,info
        page.screenshot(path=str(out/(name+'.png')))
        page.evaluate('document.querySelector("audio").play()')
        page.wait_for_function('document.querySelector("audio").currentTime > 1.0',timeout=10000)
        page.evaluate('''()=>{const a=document.querySelector('audio');a.currentTime=a.duration-1.3}''')
        page.wait_for_function('document.querySelector("audio").ended',timeout=12000)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('footer a').get_attribute('href')=='../../'
        assert not errors and not external,(errors,external)
        print(name,json.dumps(info),'start and seek to natural end passed; no page errors/external requests')
        page.close()
    browser.close()

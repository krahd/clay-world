"""Offline Chromium; real-duration desktop plus mobile-emulated seek checks."""
from pathlib import Path
import sys,time,json
from playwright.sync_api import sync_playwright
source=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for label,w,h,touch in [('desktop',1280,850,False),('portrait',390,844,True),('narrow',320,640,True)]:
        page=browser.new_page(viewport={'width':w,'height':h},is_mobile=touch,has_touch=touch,device_scale_factor=1)
        errors=[];external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(source,wait_until='domcontentloaded',timeout=30000)
        page.wait_for_function('document.querySelector("audio").readyState>=2',timeout=20000)
        info=page.evaluate('''async()=>{const a=document.querySelector('audio');const ac=new AudioContext();const d=await ac.decodeAudioData(await (await fetch(a.src)).arrayBuffer());const r={duration:a.duration,decoded:d.duration,channels:d.numberOfChannels};await ac.close();return r}''')
        assert abs(info['duration']-28)<.02 and abs(info['decoded']-28)<.02 and info['channels']==2,info
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/(label+'.png')))
        page.evaluate('''()=>{const a=document.querySelector('audio');window.events=[];for(const n of ['waiting','stalled','error','seeking','pause'])a.addEventListener(n,()=>window.events.push([n,a.currentTime]));return a.play()}''')
        start=time.monotonic()
        if touch:
            page.wait_for_function('document.querySelector("audio").currentTime>0.5')
            page.evaluate('document.querySelector("audio").currentTime=27')
        page.wait_for_function('document.querySelector("audio").ended',timeout=35000)
        elapsed=time.monotonic()-start; history=page.evaluate('window.events')
        if not touch:
            assert 26.5<elapsed<33 and all(n=='pause' and t>=27.99 for n,t in history),(elapsed,history)
        assert not errors and not external,(errors,external)
        print(label,json.dumps(info),'elapsed',round(elapsed,2),'events',history,flush=True)
        page.close()
    browser.close()

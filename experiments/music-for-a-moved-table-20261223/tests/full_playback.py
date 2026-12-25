"""Optional real-duration offline Chromium check. Does not verify audible sound."""
import sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    page=browser.new_page(viewport={'width':1280,'height':850})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(Path(sys.argv[1]).read_text(),wait_until='domcontentloaded',timeout=45000)
    page.wait_for_function('document.querySelector("audio").readyState >= 2')
    page.evaluate('''()=>{const a=document.querySelector('audio');window.interruptions=[];for(const n of ['waiting','stalled','error','seeking','pause'])a.addEventListener(n,()=>window.interruptions.push([n,a.currentTime]));return a.play()}''')
    t=time.monotonic();page.wait_for_function('document.querySelector("audio").ended',timeout=85000)
    elapsed=time.monotonic()-t
    info=page.evaluate('''()=>({time:document.querySelector('audio').currentTime,interruptions:window.interruptions})''')
    assert 72<elapsed<83 and abs(info['time']-74.12)<.03 and not errors
    assert all(n=='pause' and t>=74.11 for n,t in info['interruptions']),info
    print(f'Actual elapsed {elapsed:.2f}s, ended {info}; no seeking or stalls. No human listening verified.')
    browser.close()

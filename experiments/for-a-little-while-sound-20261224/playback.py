from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,time
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1000,'height':700})
    page.set_content(Path(sys.argv[1]).read_text());page.wait_for_function('document.querySelector("audio").readyState>=2')
    start=time.monotonic();page.locator('#play').click()
    for t in [8,18,26,32,40,48]:
        page.wait_for_function('(t)=>document.querySelector("audio").currentTime>=t',arg=t,timeout=18000)
        print(t,'seconds, elapsed',round(time.monotonic()-start,2),flush=True)
    page.wait_for_function('document.querySelector("audio").ended',timeout=12000)
    elapsed=time.monotonic()-start
    assert 50<=elapsed<=60 and page.locator('#play').inner_text()=='Replay'
    print('Uninterrupted playback ended',round(elapsed,2),'seconds',flush=True)
    b.close()

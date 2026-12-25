from pathlib import Path
from playwright.sync_api import sync_playwright
from time import monotonic
import sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1200,'height':800});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(Path(sys.argv[1]).read_text(encoding='utf-8'));page.locator('#play').click();start=monotonic()
    for threshold in (8,18,26,32,42,52):
        page.wait_for_function('(t)=>Number(document.querySelector("#seek").value)>=t',arg=threshold,timeout=20000)
        print('film',threshold,'s; elapsed',round(monotonic()-start,2),'s',flush=True)
    assert page.locator('#play').inner_text()=='Replay';assert 50<monotonic()-start<58;assert not errors,errors
    print('complete uninterrupted headless playback; no page errors')
    b.close()

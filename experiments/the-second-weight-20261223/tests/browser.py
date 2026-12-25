"""Offline browser test: python tests/browser.py path/to/built.html [evidence-dir]."""
from pathlib import Path
import sys, time
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(); evidence=Path(sys.argv[2]) if len(sys.argv)>2 else None
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for name,opts in [('desktop',dict(viewport={'width':1200,'height':900})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2))]:
        page=browser.new_page(**opts,reduced_motion='reduce'); errors=[]; requests=[]
        page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r: requests.append(r.url))
        page.set_content(html,timeout=30000)
        assert page.locator('#play').inner_text()=='Begin'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        for t in [0,16,38]:
            state=page.evaluate(f'artTest.seek({t}); artTest.state()')
            assert state['time']==t and not state['playing'] and abs(state['release']-12.933333333333334)<1e-9
            if evidence:page.screenshot(path=str(evidence/f'{name}-{t}.png'),timeout=30000)
        assert page.locator('#play').inner_text()=='Replay'
        page.locator('#play').click();page.wait_for_timeout(600);assert page.evaluate('artTest.state().playing && artTest.state().time>0')
        page.locator('#play').click();assert not page.evaluate('artTest.state().playing')
        assert not requests and not errors,(requests,errors)
        print(name,'passed',flush=True);page.close()
    browser.close()

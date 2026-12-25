import sys,time,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();output=Path(sys.argv[2]);out={}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html)
    page.locator('img').first.evaluate('(e)=>e.decode()');page.locator('img').last.evaluate('(e)=>e.decode()')
    t=time.monotonic();page.get_by_role('button',name='Repeat exposure').click();page.get_by_role('button',name='Pause exposure').wait_for(timeout=3000)
    page.wait_for_timeout(21000);page.screenshot(path=str(output.with_name('1440-mid-exposure.png')))
    page.get_by_role('button',name='Repeat exposure').wait_for(timeout=26000);wall=time.monotonic()-t
    assert 41.8<=wall<=46 and not errors
    out={'elapsed_wall_seconds':wall,'nominal_seconds':42,'page_errors':errors,'completed':True};browser.close()
output.write_text(json.dumps(out,indent=2)+'\n');print(out)

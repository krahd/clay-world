from playwright.sync_api import sync_playwright
from pathlib import Path
import time,sys
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 c=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce')
 page=c.new_page();page.set_content(Path(sys.argv[1]).read_text(),wait_until='load');h=page.locator('#surface');page.wait_for_function("document.querySelector('#surface').dataset.marks==='0'");r=h.bounding_box()
 page.mouse.move(r['x']+r['width']*.21,r['y']+r['height']*.52);page.mouse.down();page.mouse.move(r['x']+r['width']*.78,r['y']+r['height']*.52,steps=30);page.mouse.up();page.locator('#still').click();t=time.monotonic();page.wait_for_function("+document.querySelector('#surface').dataset.time>=18",timeout=60000);print('18s simulated, wall:',time.monotonic()-t);page.locator('#still').click();page.screenshot(path=sys.argv[2]);b.close()

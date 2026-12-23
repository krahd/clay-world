from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 p=b.new_context(viewport={'width':1100,'height':860},offline=True).new_page();p.set_content(html);p.wait_for_function("+document.querySelector('#stage').dataset.rows>=1");s=p.locator('#stage');a=int(s.get_attribute('data-rows'));t=time.monotonic();p.wait_for_timeout(10000);z=int(s.get_attribute('data-rows'));elapsed=time.monotonic()-t;print(json.dumps(dict(start=a,end=z,elapsed=elapsed,rows_per_second=(z-a)/elapsed,expected=6)));b.close()

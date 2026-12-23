from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,time
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True);c=b.new_context(viewport={'width':1100,'height':850},offline=True);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load');s=page.locator('#surface');r=s.bounding_box();t0=time.monotonic();start=page.evaluate('m.time');d0=float(s.get_attribute('data-dose'))
 for u,v in [(.37,.32),(.49,.47),(.59,.65)]:
  page.mouse.click(r['x']+r['width']*u,r['y']+r['height']*v);page.wait_for_timeout(5500)
 end=page.evaluate('m.time');d1=float(s.get_attribute('data-dose'));elapsed=time.monotonic()-t0;page.locator('#lamp').click();page.screenshot(path=out/'desktop-real-time.png');assert d1>d0 and end>start and not errors
 b.close()
result={'wallSeconds':elapsed,'modelSeconds':end-start,'doseBefore':d0,'doseAfter':d1,'pageErrors':errors,'note':'single local software browser sample, not sustained or hardware performance'};(out/'elapsed.json').write_text(json.dumps(result,indent=2));print(result)

from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,time
html=Path(sys.argv[1]);out=Path(sys.argv[2]);
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 page.set_content(html.read_text());page.locator('button').click();start=time.monotonic();t0=page.evaluate('t');page.wait_for_timeout(8000);t1=page.evaluate('t');dt=time.monotonic()-start;page.locator('button').click();paused=page.evaluate('t');page.wait_for_timeout(300);assert page.evaluate('t')==paused;stats={'sample_wall_seconds':dt,'score_seconds':t1-t0,'ratio':(t1-t0)/dt};b.close()
 out.write_text(json.dumps(stats,indent=2)+'\n');print(stats)

"""Real elapsed-time traversal of the complete score, using in-memory Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, time, json
html=Path(sys.argv[1]).read_text(); result=Path(sys.argv[2]);
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':800},reduced_motion='reduce');errors=[];requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
 assert page.locator('#play').inner_text()=='Play'
 start=time.monotonic();page.locator('#play').click();page.wait_for_function('t===DURATION && !playing',timeout=110000,polling=500);elapsed=time.monotonic()-start
 assert 90<=elapsed<=108,elapsed
 assert page.locator('#play').inner_text()=='Replay';assert not errors,errors;assert not requests,requests
 result.write_text(json.dumps({'duration_score':page.evaluate('t'),'wall_seconds':elapsed,'page_errors':errors,'network_requests':requests,'method':'in-memory Chromium; 1100x800 viewport'},indent=2)+'\n');b.close()
print('Complete 92-second playback, wall seconds:',elapsed)

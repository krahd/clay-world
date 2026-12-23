"""Ordinary-time playback. No seek or simulated clock. Usage: as non-root, python tests/full-playback.py standalone.html receipt.json"""
from pathlib import Path
import json,sys,time,hashlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,timeout=12000)
 page=b.new_page(viewport={'width':1500,'height':1000});err=[];requests=[]
 page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.context.set_offline(True);page.set_content(Path(sys.argv[1]).read_text());page.wait_for_function('window.transitTest?.state().ready',timeout=12000)
 pixels=lambda:hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest()
 start=pixels();t=time.monotonic();page.locator('#play').click()
 page.wait_for_function('transitTest.state().ended&&!transitTest.state().playing',timeout=102000)
 wall=time.monotonic()-t;assert 93.5<=wall<102 and pixels()==start and not err and not requests
 result={'wall_seconds':wall,'final':page.evaluate('transitTest.state()'),'blank_canvas_sha256':start,'errors':err,'external_requests':requests,'passed':True}
 Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True);b.close()

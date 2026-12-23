from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib
html=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True); results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 for name,options in [('desktop',dict(viewport={'width':1280,'height':850})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'))]:
  c=b.new_context(**options); page=c.new_page(); errors=[]; req=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  c.set_offline(True);page.set_content(html.read_text()); page.locator('#play').wait_for();page.wait_for_function('!document.querySelector("#play").disabled');page.wait_for_function('document.querySelector("audio").readyState>=2');
  duration=page.locator('audio').evaluate('(a)=>a.duration');assert 45.9<duration<46.2,duration
  hashes=[]
  for t in [0,2.8,22.1,30.4,46]:
   page.evaluate('(t)=>art.render(t)',t); hashes.append(hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest());page.screenshot(path=str(out/f'{name}-{t}.png'))
  assert hashes[0]==hashes[-1] and len(set(hashes))==4,hashes
  if name=='portrait':page.locator('#play').tap()
  else:page.locator('#play').focus();page.keyboard.press('Space')
  page.wait_for_function('document.querySelector("audio").currentTime>2.2',timeout=6000)
  assert page.locator('#play').inner_text()=='Pause';page.locator('#play').click();t=page.locator('audio').evaluate('(a)=>a.currentTime');page.wait_for_timeout(250);assert abs(page.locator('audio').evaluate('(a)=>a.currentTime')-t)<.05
  page.locator('#reset').click();page.wait_for_function('document.querySelector("audio").currentTime===0');assert not errors and not req,(errors,req)
  results.append(dict(name=name,duration=duration,actual_playback_seconds=t,frames=hashes,errors=errors,external_requests=req));c.close()
 b.close()
assert results[0]['frames']==results[1]['frames'];
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

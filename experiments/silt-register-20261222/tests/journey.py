from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time,math
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 c=b.new_context(viewport={'width':1100,'height':860},offline=True);p=c.new_page();errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);p.set_content(html);stage=p.locator('#stage');p.wait_for_function("+document.querySelector('#stage').dataset.rows>=1");t=time.monotonic();r=stage.bounding_box()
 def xy(x,y):return r['x']+r['width']*x/500,r['y']+r['height']*y/600
 def row():return int(stage.get_attribute('data-rows'))
 def wait(n):p.wait_for_function('n=>+document.querySelector("#stage").dataset.rows>=n',arg=n,timeout=70000)
 # Browser pointer only, no simulation stepping or virtual time. Alternate hold, slow sweeps and sudden shifts.
 p.mouse.move(*xy(250,85));p.mouse.down()
 for target in [20,40,60,80,100,120,140,160,180,200,220,240,260,280,300,320,340,360]:
  wait(target);x=250+108*math.sin(target/37);p.mouse.move(*xy(x,85),steps=12)
  if target in (120,240,360):p.screenshot(path=out/f'journey-{target}.png')
 p.mouse.up();wait(384);assert p.locator('#pause').is_disabled();p.screenshot(path=out/'journey-final.png');elapsed=time.monotonic()-t
 data=p.evaluate('''()=>({row:m.row,source:m.source,printed:m.printed,retained:m.retained,actualError:Math.abs(m.sheet.reduce((a,b)=>a+b,0)+m.caught.reduce((a,b)=>a+b,0)-m.source)})''');assert data['row']==384 and data['actualError']/data['source']<1e-7;assert not errors and not requests
 p.locator('#reset').click();p.wait_for_function("+document.querySelector('#stage').dataset.rows<5");assert not p.locator('#pause').is_disabled();data.update(elapsed_after_first_row=elapsed,errors=errors,requests=requests,reset=True);(out/'journey.json').write_text(json.dumps(data,indent=2));print(data,flush=True);b.close()

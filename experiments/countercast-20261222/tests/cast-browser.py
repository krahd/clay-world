from pathlib import Path
from playwright.sync_api import sync_playwright
import json,time
root=Path(__file__).resolve().parents[1];out=root/'evidence';res=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for name in ['turning-clay','countercast']:
  c=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce');page=c.new_page();err=[];http=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content((root/f'{name}.html').read_text(),wait_until='load');can=page.locator('canvas');page.wait_for_function("document.querySelector('canvas').dataset.marks==='0'");r=can.bounding_box();x=r['x']+r['width']*.43;y=r['y']+r['height']*.37;page.mouse.move(x,y);page.mouse.down()
  # three connected strokes, same physical input on still material
  for a,d in [(.12,.07),(.03,.16),(.15,.23)]:page.mouse.move(x+r['width']*a,y+r['height']*d,steps=12)
  page.mouse.up();n=int(can.get_attribute('data-marks'));page.screenshot(path=out/f'{name}-matched-front.png');page.locator('#turn').click();page.wait_for_function("+document.querySelector('canvas').dataset.phase>.495",timeout=60000);page.locator('#turn').click();phase=float(can.get_attribute('data-phase'));assert .49<phase<.55;page.screenshot(path=out/f'{name}-matched-reverse.png');assert int(can.get_attribute('data-marks'))==n;assert not err and not http,(err,http);res.append({'name':name,'marks':n,'phase':phase,'errors':err,'requests':http});c.close()
 b.close()
 assert res[0]['marks']==res[1]['marks'];(out/'cast-browser.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))

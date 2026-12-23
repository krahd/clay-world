from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True);res={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':830})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  ctx=b.new_context(offline=True,reduced_motion='reduce',**opts);pg=ctx.new_page();errs=[];req=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:req.append(r.url));pg.set_content(html);c=pg.locator('canvas');get=lambda:c.evaluate('(c)=>c.toDataURL()');initial=get();pg.screenshot(path=str(out/(name+'-initial.png')));box=c.bounding_box();x=box['x']+box['width']*.5;y=box['y']+box['height']*.5
  if name=='desktop':pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+box['width']*.16,y,steps=12);pg.mouse.up()
  else:pg.touchscreen.tap(x,y)
  print(name,c.get_attribute('data-source'),errs,box,flush=True);assert c.get_attribute('data-source')=='none';assert get()!=initial
  pg.locator('#toggle').click();pg.wait_for_timeout(3500);pg.locator('#toggle').click();pg.screenshot(path=str(out/(name+'-after.png')));assert int(c.get_attribute('data-steps'))>100
  pg.locator('#reset').click();assert get()==initial
  c.focus();pg.keyboard.press('ArrowRight');pg.keyboard.press('Space');assert int(c.get_attribute('data-steps'))==90;pg.locator('#reset').click();assert get()==initial
  assert not errs and not req,(errs,req);res[name]={'reset_exact':True,'keyboard':True,'pointer_release':True,'errors':errs,'requests':req};ctx.close()
 b.close()
(out/'browser.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))

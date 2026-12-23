import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 for mobile in (False,True):
  ctx=b.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},is_mobile=mobile,has_touch=mobile,offline=True)
  page=ctx.new_page();errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:network.append(req.url) if req.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');img=page.locator('#object');img.evaluate('(el)=>el.decode()');assert img.get_attribute('data-mode')=='clay'
  prefix='portrait' if mobile else 'desktop';page.screenshot(path=str(out/f'{prefix}-clay.png'))
  page.locator('[data-mode=fold]').click();img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{prefix}-fold-00.png'))
  box=img.bounding_box();x=box['x']+box['width']*.25;y=box['y']+box['height']*.5;end=x+box['width']*.25
  if mobile:
   c=ctx.new_cdp_session(page);c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]});c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(end,y,steps=12);page.mouse.up()
  v=int(img.get_attribute('data-index'));assert v==6,v;img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{prefix}-fold-06.png'))
  page.locator('[data-mode=channels]').click();assert img.get_attribute('data-index')=='6';img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{prefix}-channels-06.png'))
  page.locator('[data-mode=section]').click();assert img.get_attribute('data-index')=='6';img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{prefix}-section-06.png'))
  page.locator('#reset').click();assert img.get_attribute('data-index')=='0' and img.get_attribute('data-mode')=='clay'
  page.locator('#left').click();assert img.get_attribute('data-index')=='23';page.locator('#right').click();assert img.get_attribute('data-index')=='0'
  if not mobile:
   img.focus();page.keyboard.press('ArrowRight');assert img.get_attribute('data-index')=='1';page.keyboard.press('Home');assert img.get_attribute('data-index')=='0'
  # Verify every view decodes during a complete orbit of each material state.
  for m in ('clay','section','fold','channels'):
   page.locator('button[data-mode='+m+']').click()
   for i in range(24):
    assert img.get_attribute('data-index')==str(i);img.evaluate('(el)=>el.decode()');page.locator('#right').click()
   assert img.get_attribute('data-index')=='0'
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors and not network,(errors,network)
  results.append({'mobile':mobile,'drag_index':v,'mode_preserves_angle':True,'wrap_reset':True,'decoded_orbit_views':96,'errors':errors,'network_requests':network});ctx.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

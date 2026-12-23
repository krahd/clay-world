import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 for mobile in (False,True):
  ctx=b.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},is_mobile=mobile,has_touch=mobile,offline=True)
  page=ctx.new_page();errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:network.append(req.url) if req.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until="load");image=page.locator('#object');image.evaluate('(el)=>el.decode()');assert page.locator('#depth').input_value()=='0';page.screenshot(path=str(out/('portrait-surface.png' if mobile else 'desktop-surface.png')))
  box=image.bounding_box();x=box['x']+box['width']*.2;y=box['y']+box['height']*.5;end=x+box['width']*.4
  if mobile:
   c=ctx.new_cdp_session(page)
   c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]})
   c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(end,y,steps=12);page.mouse.up()
  v=int(page.locator('#depth').input_value());assert 38<=v<=42,v;image.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/('portrait-section.png' if mobile else 'desktop-section.png')))
  if not mobile:
   image.focus();page.keyboard.press('ArrowRight');assert int(page.locator('#depth').input_value())==v+1;page.keyboard.press('End');assert page.locator('#depth').input_value()=='80';image.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/'desktop-beyond.png'));page.keyboard.press('Home');assert page.locator('#depth').input_value()=='0'
   page.locator('#depth').focus();page.keyboard.press('ArrowRight');assert page.locator('#depth').input_value()=='1'
  page.locator('#return').click();assert page.locator('#depth').input_value()=='0';image.evaluate('(el)=>el.decode()');assert not errors and not network,(errors,network)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');results.append({'mobile':mobile,'drag_section':v,'reset':True,'page_errors':errors,'network_requests':network});ctx.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

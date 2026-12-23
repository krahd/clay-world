from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 for mobile in (False,True):
  c=b.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce')
  page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');stage=page.locator('#stage');prefix='portrait' if mobile else 'desktop'
  def wait_frame(i):page.wait_for_function(f'witnessState().displayed==={i}',timeout=8000)
  wait_frame(0);assert not page.evaluate('witnessState().playing');page.screenshot(path=str(out/f'{prefix}-meeting.png'))
  box=stage.bounding_box();x=box['x']+box['width']*.30;y=box['y']+box['height']*.5;end=x+box['width']*.25
  if mobile:
   cdp=c.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(end,y,steps=8);page.mouse.up()
  page.wait_for_function('witnessState().displayed>=44 && witnessState().displayed<=46 && !witnessState().dragging');dragged=page.evaluate('witnessState().displayed');page.screenshot(path=str(out/f'{prefix}-separation.png'))
  if not mobile:
   stage.focus();page.keyboard.press('Home');wait_frame(0);page.keyboard.press('ArrowLeft');wait_frame(179);page.keyboard.press('ArrowRight');wait_frame(0);page.keyboard.press('Shift+ArrowRight');wait_frame(10)
  page.locator('#reset').click();wait_frame(0);page.locator('#play').click();page.wait_for_function('witnessState().displayed>=4');page.locator('#play').click();page.wait_for_timeout(250);held=page.evaluate('witnessState().displayed');page.wait_for_timeout(450);assert page.evaluate('witnessState().displayed')==held
  assert page.evaluate('witnessState().cached<=16 && !witnessState().playing && document.documentElement.scrollWidth<=innerWidth');assert not errors and not requests,(errors,requests)
  results.append({'mobile':mobile,'dragged_frame':dragged,'held_frame':held,'reduced_motion_respected':True,'page_errors':errors,'http_requests':requests});c.close()
 c=b.new_context(viewport={'width':1100,'height':800},offline=True);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load');assert page.evaluate('witnessState().playing');seen=set();start=time.monotonic()
 while time.monotonic()-start<21:
  seen.add(page.evaluate('witnessState().displayed'));page.wait_for_timeout(38)
 page.locator('#play').click();assert len(seen)>=165,(len(seen),sorted(set(range(180))-seen));assert not errors;results.append({'normal_playback_seconds':round(time.monotonic()-start,2),'observed_distinct_frames':len(seen-{ -1}),'page_errors':errors});c.close();b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

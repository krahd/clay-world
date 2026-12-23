from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys,time
html=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);res=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 for mobile in (False,True):
  c=b.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},is_mobile=mobile,has_touch=mobile,offline=True,reduced_motion='reduce')
  pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  pg.set_content(html.read_text(),wait_until='load');pg.wait_for_function('studyState().ready');s=pg.locator('canvas');box=s.bounding_box();x=box['x']+box['width']*.3;y=box['y']+box['height']*.5;end=x+box['width']*.25;prefix='portrait' if mobile else 'desktop'
  pg.screenshot(path=str(out/f'{prefix}-meeting.png'))
  if mobile:
   cdp=c.new_cdp_session(pg);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  else:
   pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(end,y,steps=8);pg.mouse.up()
  pg.wait_for_function('studyState().a>=22&&studyState().a<=23&&!studyState().dragging');before=pg.evaluate('studyState()');assert before['b']==0,before;pg.screenshot(path=str(out/f'{prefix}-delayed.png'));t=time.monotonic();pg.wait_for_function('studyState().a===studyState().b');elapsed=time.monotonic()-t;after=pg.evaluate('studyState()');assert 0.8<elapsed<3.0,elapsed;pg.screenshot(path=str(out/f'{prefix}-caught-up.png'))
  pg.locator('#mode').click();s.focus();pg.keyboard.press('Shift+ArrowRight');pg.wait_for_function('studyState().a===studyState().b&&studyState().locked');locked=pg.evaluate('studyState()');assert locked['a']==(after['a']+10)%90
  pg.locator('#mode').click();s.focus();pg.keyboard.press('ArrowRight');assert pg.evaluate('studyState().a!==studyState().b');pg.locator('#reset').click();pg.wait_for_timeout(2600);assert pg.evaluate('studyState().a===0&&studyState().b===0&&studyState().pending===0');assert not errors and not requests,(errors,requests);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');res.append({'mobile':mobile,'immediate':before,'caught_up':after,'remaining_delay_seconds':elapsed,'locked':locked,'reset_no_stale_events':True,'errors':errors,'requests':requests});c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))

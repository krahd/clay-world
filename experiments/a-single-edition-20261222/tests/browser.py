from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 for mobile in (False,True):
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1200,'height':860},is_mobile=mobile,has_touch=mobile,offline=True);page=c.new_page();page.set_default_timeout(8000);errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');s=page.locator('#clay');paper=page.locator('#paper');page.wait_for_function("document.querySelector('#clay').dataset.transfer !== undefined");name='portrait' if mobile else 'desktop';page.screenshot(path=out/f'{name}-initial.png');r=paper.bounding_box()
  def xy(x,y):return r['x']+r['width']*(x+1)/2,r['y']+r['height']*(y+1)/2
  if mobile:
   session=c.new_cdp_session(page)
   def touch(kind,points):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':0} for x,y in points]})
   touch('touchStart',[xy(-.35,-.40)]);touch('touchMove',[xy(-.23,-.37)]);touch('touchEnd',[])
   page.wait_for_function("+document.querySelector('#clay').dataset.strokes===1");page.locator('#turn').tap();touch('touchStart',[xy(.3,.25)]);touch('touchEnd',[])
  else:
   page.mouse.move(*xy(-.38,-.41));page.mouse.down();page.mouse.move(*xy(-.29,-.39),steps=8);page.mouse.up();page.wait_for_function("+document.querySelector('#clay').dataset.strokes===1");page.mouse.move(5,5);page.screenshot(path=out/'desktop-first.png')
   for p in [(0.28,-.18),(-.12,.42),(.46,.42)]:
    page.locator('#turn').click();page.mouse.click(*xy(*p))
   paper.focus();page.keyboard.press('ArrowLeft');page.keyboard.press('q');page.keyboard.press('Enter');paper.blur()
  page.wait_for_function("+document.querySelector('#clay').dataset.strokes>=2");page.screenshot(path=out/f'{name}-transfer.png');value=float(s.get_attribute('data-transfer'));strokes=int(s.get_attribute('data-strokes'));conservation=page.evaluate('Math.abs(m.clay.reduce((a,b)=>a+b,0)+m.paper.reduce((a,b)=>a+b,0)-m.initial)');assert conservation<1e-6
  page.locator('#renew').click();assert float(s.get_attribute('data-transfer'))==0
  assert not errs and not req,(errs,req)
  results.append(dict(viewport=name,transfer=value,strokes=strokes,conservation_error=conservation,errors=errs,requests=req,reset=True));c.close()
  (out/'browser.json').write_text(json.dumps(results,indent=2));print(results[-1],flush=True)
 b.close()

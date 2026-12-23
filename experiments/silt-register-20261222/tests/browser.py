from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,timeout=12000)
 for mobile in (False,True):
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':860},is_mobile=mobile,has_touch=mobile,offline=True);p=c.new_page();errs=[];requests=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);p.set_content(html);stage=p.locator('#stage');stage.wait_for();p.wait_for_function("+document.querySelector('#stage').dataset.rows>=6");name='portrait' if mobile else 'desktop';r=stage.bounding_box()
  def xy(x,y):return r['x']+r['width']*x/500,r['y']+r['height']*y/600
  if mobile:
   cd=c.new_cdp_session(p)
   def touch(kind,pts):cd.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':0} for x,y in pts]})
   touch('touchStart',[xy(250,85)]);touch('touchMove',[xy(110,85)]);touch('touchEnd',[])
  else:
   p.mouse.move(*xy(250,85));p.mouse.down();p.mouse.move(*xy(110,85),steps=8);p.mouse.up()
  p.wait_for_function("+document.querySelector('#stage').dataset.position<.3");p.wait_for_function("+document.querySelector('#stage').dataset.rows>=20");p.locator('#pause').click();row=int(stage.get_attribute('data-rows'));p.wait_for_timeout(350);assert int(stage.get_attribute('data-rows'))==row
  stage.focus();p.keyboard.press('ArrowRight');p.wait_for_function("+document.querySelector('#stage').dataset.position>.225");p.screenshot(path=out/f'{name}-ordinary.png')
  # Separate accelerated full-sheet render, using same model and renderer, not a real-time journey.
  if not mobile:
   p.evaluate("document.activeElement.blur()")
   for clog in (True,False):
    p.evaluate('''clog=>{m=create(clog);stopped=true;for(let j=0;j<H;j++){m.x=.5+.27*Math.sin(j/43);step(m);}draw();}''',clog);p.screenshot(path=out/('clogged.png' if clog else 'open.png'))
   p.evaluate('''()=>{m=create(true);stopped=true;for(let j=0;j<H;j++)step(m);draw();}''');p.screenshot(path=out/'stationary.png')
  err=p.evaluate('Math.abs(m.source-m.printed-m.retained)');assert err<1e-5
  p.locator('#reset').click();p.wait_for_function("+document.querySelector('#stage').dataset.rows<5");assert not errs and not requests,(errs,requests);results.append(dict(viewport=name,ordinary_rows=row,conservation_error=err,errors=errs,requests=requests,reset=True));c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(results)

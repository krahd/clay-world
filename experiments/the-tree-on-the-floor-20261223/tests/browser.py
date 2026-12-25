from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(1440,900),(390,844),(320,640)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=w<500);errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html);page.wait_for_function('window.workState && workState().retained===134400');st=lambda:page.evaluate('workState()');rect=page.locator('canvas').bounding_box();size=page.locator('canvas').evaluate('(c)=>[c.width,c.height]');assert rect['y']+rect['height']<=page.locator('footer').bounding_box()['y']+.5
  def xy(x,y):
   l=st()['layout'];return (rect['x']+(l['X']+x*l['S'])*rect['width']/size[0],rect['y']+(l['Y']+y*l['S'])*rect['height']/size[1])
  page.screenshot(path=str(out/f'{w}-initial.png'));a=xy(-1,236);z=xy(321,236)
  if w>=500:
   page.mouse.move(*a);page.mouse.down();page.mouse.move(*z,steps=20);page.mouse.up()
  else:
   cdp=page.context.new_cdp_session(page);touch=lambda typ,pts:cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]});touch('touchStart',[(1,a)]);touch('touchMove',[(1,z)]);touch('touchEnd',[])
  page.wait_for_function('workState().pieces===1');f=st();assert f['fallen']>57000 and sum(f[k] for k in ['fallen','retained','kerf'])==f['total'],f;page.screenshot(path=str(out/f'{w}-falling.png'));page.wait_for_function('workState().settled',timeout=15000);page.screenshot(path=str(out/f'{w}-settled.png'));assert st()['positions']!=f['positions'];page.locator('button').click();assert st()['retained']==134400 and st()['pieces']==0;page.locator('canvas').focus();page.keyboard.press('Space');page.keyboard.press('ArrowRight');page.keyboard.press('Space');assert st()['kerf']>0;assert not requests and not errors,(requests,errors);print(w,f['fallen'],f['kerf'],flush=True);page.close()
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.set_content(html);page.wait_for_function('window.workState && workState().retained===134400');st=lambda:page.evaluate('workState()')
 def xy(x,y):
  q=page.locator('canvas').bounding_box();size=page.locator('canvas').evaluate('(c)=>[c.width,c.height]');l=st()['layout'];return(q['x']+(l['X']+x*l['S'])*q['width']/size[0],q['y']+(l['Y']+y*l['S'])*q['height']/size[1])
 page.mouse.move(*xy(60,100));page.mouse.down();page.mouse.move(*xy(72,100));before=st()['kerf'];page.set_viewport_size({'width':1000,'height':900});page.wait_for_timeout(200);page.mouse.move(*xy(73,100));page.mouse.up();assert st()['kerf']==before,'resize produced accidental incision';page.locator('button').click()
 for y in [260,130]:
  page.mouse.move(*xy(-1,y));page.mouse.down();page.mouse.move(*xy(321,y),steps=12);page.mouse.up()
 f=st();assert f['pieces']==2 and f['settled'] and sum(f[k] for k in ['fallen','retained','kerf'])==f['total'],f;page.screenshot(path=str(out/'multiple-reduced.png'));print('resize, repeated cuts, reduced motion passed',flush=True);page.close();b.close()

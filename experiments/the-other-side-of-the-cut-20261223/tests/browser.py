from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(1440,900),(390,844),(320,640)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=w<500);errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url));page.set_content(html);page.wait_for_function('window.paperState && paperState().remaining>0');state=lambda:page.evaluate('paperState()');a=state();assert a['invalid']==0 and a['remaining']+a['transferred']==a['total'];rect=page.locator('canvas').bounding_box();assert rect['y']+rect['height']<=page.locator('footer').bounding_box()['y']+.5;size=page.locator('canvas').evaluate('(c)=>[c.width,c.height]');S=a['layout']['S'];X,Y=a['layout']['first'];
  def xy(x,y):return (rect['x']+(X+x*S)*rect['width']/size[0],rect['y']+(Y+y*S)*rect['height']/size[1])
  page.screenshot(path=str(out/f'{w}-initial.png'));start=xy(124,344);end=xy(200,344)
  if w>=500:
   page.mouse.move(*start);page.mouse.down();page.mouse.move(*end,steps=16);page.mouse.up()
  else:
   cdp=page.context.new_cdp_session(page);touch=lambda typ,pts:cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]});touch('touchStart',[(1,start)]);touch('touchStart',[(1,start),(2,end)]);touch('touchMove',[(1,xy(127,344)),(2,end)]);touch('touchEnd',[]);assert state()['remaining']>a['remaining']-100;page.locator('#reset').click();touch('touchStart',[(1,start)]);touch('touchMove',[(1,end)]);touch('touchEnd',[])
  z=state();assert z['remaining']<a['remaining']-15000 and z['invalid']==0 and z['remaining']+z['transferred']==z['total'],z;page.screenshot(path=str(out/f'{w}-complete.png'));page.locator('#reset').click();assert state()==a;page.locator('canvas').focus();page.keyboard.press('Space');page.keyboard.press('ArrowRight');page.keyboard.press('Space');assert state()['invalid']==0 and state()['remaining']<a['remaining'];assert not errors and not network,(errors,network);print(w,a['remaining'],z['remaining'],z['transferred']);page.close()
 b.close()

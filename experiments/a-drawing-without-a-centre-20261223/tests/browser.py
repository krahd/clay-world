from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(1200,900),(390,844),(320,640)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=w<500)
  errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url))
  page.set_content(html); page.wait_for_function('window.paperState && paperState().remaining > 0')
  initial=page.evaluate('paperState().remaining'); assert 128000<initial<134400
  r=page.locator('canvas').bounding_box(); assert r['width']<=w+.1 and r['height']<=h+.1
  def point(x,y):return (r['x']+(175+1.72*x)*r['width']/900,r['y']+(65+1.72*y)*r['height']/920)
  if w==1200:page.screenshot(path=str(out/'initial.png'))
  # Join the wrist endpoints, causing the outlined hand to detach.
  for a,z in [((124,344),(200,344))]:
   page.mouse.move(*point(*a));page.mouse.down();page.mouse.move(*point(*z),steps=8);page.mouse.up()
  state=page.evaluate('paperState()');print(w,h,'initial',initial,'after joining',state,flush=True)
  assert state['remaining'] < initial-15000 and state['falling']>=1
  if w==1200:
   page.wait_for_timeout(380);page.screenshot(path=str(out/'falling.png'));page.wait_for_timeout(3800);assert page.evaluate('paperState().falling')==0;page.screenshot(path=str(out/'after.png'))
  # Independent closed rectangle in the margin; verify irreversible detachment.
  a=page.evaluate('paperState().remaining'); coords=[(12,100),(50,100),(50,160),(12,160),(12,100)]
  page.mouse.move(*point(*coords[0]));page.mouse.down()
  for v in coords[1:]:page.mouse.move(*point(*v),steps=5)
  page.mouse.up();assert page.evaluate('paperState().remaining')<a-2000
  if w==1200:page.screenshot(path=str(out/'additional-cut.png'));page.wait_for_timeout(3800);page.screenshot(path=str(out/'after-additional-cut.png'))
  page.locator('#reset').click();assert page.evaluate('paperState().remaining')==initial
  page.locator('canvas').focus();page.keyboard.press('Space');page.keyboard.press('ArrowRight');page.keyboard.press('Space');assert page.evaluate('paperState().remaining')<initial
  page.locator('#reset').click();assert page.evaluate('paperState().remaining')==initial
  if w<500:
   page.touchscreen.tap(*point(100,30));assert page.evaluate('paperState().remaining')<initial
  assert not errors and not network,(errors,network)
  if w==390:page.screenshot(path=str(out/'portrait.png'))
  page.close()
 # Actual touch events in Chromium emulation, plus reduced-motion cut without falling animation.
 page=b.new_page(viewport={'width':390,'height':844},has_touch=True,reduced_motion='reduce')
 page.set_content(html);r=page.locator('canvas').bounding_box()
 def touchpoint(x,y):return {'x':r['x']+(175+1.72*x)*r['width']/900,'y':r['y']+(65+1.72*y)*r['height']/920}
 cdp=page.context.new_cdp_session(page);initial=page.evaluate('paperState().remaining')
 cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[touchpoint(124,344)]})
 for x in range(128,201,4):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[touchpoint(x,344)]})
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 state=page.evaluate('paperState()');assert state['remaining']<initial-15000 and state['falling']==0,state
 print('touch drag and reduced motion: passed',flush=True)
 page.close();b.close()

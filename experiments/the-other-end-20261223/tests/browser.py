from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,math,json
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,width,height in [('desktop',1280,900),('portrait',390,844),('narrow',320,640)]:
  touch=name!='desktop';c=b.new_context(viewport={'width':width,'height':height},has_touch=touch,is_mobile=touch,device_scale_factor=1,offline=True)
  p=c.new_page();errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.set_content(src.read_text());svg=p.locator('#scene');svg.screenshot(path=str(out/f'{name}-initial.png'))
  def coord(x,y):return p.evaluate('([x,y])=>{const m=document.querySelector("#scene").getScreenCTM();return [m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]}',[x,y])
  def state():return p.evaluate('({pose:{...s},ends:[end(s,-1),end(s,1)],tracks:tracks.map(a=>a.length),legal:legal(s)})')
  def drag(k,x,y):
   svg.scroll_into_view_if_needed();a=state()['ends'][0 if k==-1 else 1];u,v=coord(*a);X,Y=coord(x,y)
   if touch:
    cd=c.new_cdp_session(p);cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':u,'y':v}]})
    for i in range(1,17):cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':u+(X-u)*i/16,'y':v+(Y-v)*i/16}]})
    cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cd.detach()
   else:
    p.mouse.move(u,v);p.mouse.down();p.mouse.move(X,Y,steps=16);p.mouse.up()
   assert state()['legal']
  drag(-1,338,330);drag(1,140,330);drag(-1,520,330);svg.screenshot(path=str(out/f'{name}-threshold.png'));drag(-1,730,330);drag(1,680,420)
  result=state();assert result['pose']['x']>470,result;assert min(result['tracks'])>100,result;svg.screenshot(path=str(out/f'{name}-crossed.png'))
  p.get_by_role('button',name='Begin again').click();assert state()['pose']['x']==230 and state()['tracks']==[1,1]
  p.get_by_role('button',name='Green end').click();svg.focus();p.keyboard.press('ArrowDown');assert state()['pose']['y']>330;assert p.locator('#state').inner_text().startswith('Left room. Green')
  p.keyboard.press('Space');assert p.locator('#first').get_attribute('aria-pressed')=='true'
  p.get_by_role('button',name='Begin again').click();svg.focus()
  for k,seq in [(-1,'RDRDRDRDRDRDRDRDR'),(1,'UUUUUUULULULULULULU'),(-1,'RRRRRRRRRRRRRDRDR'),(-1,'RRRRRRRRRRRRRRRRR'),(1,'RRRRRDRDRDRDRDRDRDRDR')]:
   if p.locator('#first').get_attribute('aria-pressed')!=str(k==-1).lower():p.keyboard.press('Space')
   for key in seq:p.keyboard.press({'L':'ArrowLeft','R':'ArrowRight','U':'ArrowUp','D':'ArrowDown'}[key])
  assert state()['pose']['x']>470 and state()['legal'],state()
  if not touch:svg.screenshot(path=str(out/'desktop-keyboard-crossed.png'))
  p.get_by_role('button',name='Begin again').click();assert state()['tracks']==[1,1]
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors and not requests,(errors,requests)
  print(name,json.dumps(result),'reset, full keyboard crossing, no overflow, no external requests or page errors')
  c.close()
 b.close()

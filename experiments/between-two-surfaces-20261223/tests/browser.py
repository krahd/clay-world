from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for name,w,h,touch in [('desktop',1440,900,False),('portrait',390,844,True),('narrow',320,640,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,device_scale_factor=1,reduced_motion='reduce');err=[];req=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:req.append(r.url));page.context.set_offline(True);page.set_content(html);canvas=page.locator('canvas');data=lambda:canvas.evaluate('c=>c.toDataURL()');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+2');original=data();page.screenshot(path=str(out/f'{name}-both.png'));slider=page.locator('#shift');first=page.get_by_role('button',name='First plate');second=page.get_by_role('button',name='Second plate');both=page.get_by_role('button',name='Both plates');
  def activate(b):
   if touch:b.tap()
   else:b.focus();b.press('Space')
  activate(first);f=data();assert f!=original;page.screenshot(path=str(out/f'{name}-first.png'))
  if touch:
   box=slider.bounding_box();page.touchscreen.tap(box['x']+box['width']*.8,box['y']+box['height']/2)
  else:slider.focus();slider.press('ArrowRight')
  assert int(slider.input_value())!=0;assert data()==f
  activate(second);assert data()!=f;activate(both);assert data()!=original;page.screenshot(path=str(out/f'{name}-shifted.png'));assert both.get_attribute('aria-pressed')=='true';slider.fill('0');assert data()==original;page.wait_for_timeout(250);assert data()==original;assert not err and not req,(err,req);print(name+': offline controls, actual '+('touch' if touch else 'keyboard')+' shift, fixed first plate, complementary views, exact return, no autonomous animation or overflow');page.close()
 b.close()

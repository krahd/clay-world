from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,hashlib
src=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,w,h in [('desktop',1440,900),('portrait',390,844),('narrow',320,640)]:
  c=b.new_context(viewport={'width':w,'height':h},offline=True,is_mobile=name!='desktop',has_touch=name!='desktop',device_scale_factor=1);page=c.new_page();errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(src,wait_until='load');plate=page.locator('#plate');identity=plate.evaluate('(el)=>el.outerHTML');frame=page.locator('#frame')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert plate.locator('text').count()>=25;assert frame.evaluate('(el)=>el.scrollHeight<=el.clientHeight+1')
  page.screenshot(path=str(out/(name+'-whole.png')),full_page=True)
  if name=='desktop': page.get_by_role('button',name='Detail').focus();page.keyboard.press('Enter')
  else: page.get_by_role('button',name='Detail').tap()
  assert page.get_by_role('button',name='Detail').get_attribute('aria-pressed')=='true';assert frame.evaluate('(el)=>el.scrollWidth>el.clientWidth');assert identity==plate.evaluate('(el)=>el.outerHTML')
  frame.evaluate('(el)=>el.scrollLeft=450');assert frame.evaluate('(el)=>el.scrollLeft')>0
  page.screenshot(path=str(out/(name+'-detail.png')),full_page=True)
  page.get_by_role('button',name='Whole').click();assert frame.evaluate('(el)=>el.scrollLeft')==0
  page.locator('summary').click();assert page.locator('details li').count()==48;assert page.locator('details li').last.is_visible();assert not errors and not requests
  print(name,'whole/detail, pan, unchanged SVG, reset, transcript, offline OK');c.close()
 b.close()

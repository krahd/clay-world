from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,width,height in [('desktop',1280,900),('portrait',390,844),('narrow',320,640)]:
  c=b.new_context(viewport={'width':width,'height':height},has_touch=name!='desktop',is_mobile=name!='desktop',device_scale_factor=1,offline=True)
  p=c.new_page();errors=[];req=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:req.append(r.url));p.set_content(html)
  assert p.locator('h1').inner_text()=='A table in two houses'
  assert p.locator('img').count()==4
  for i in range(4):
   img=p.locator('img').nth(i);img.evaluate('(el)=>el.decode()');assert img.evaluate('(el)=>el.naturalWidth>0 && el.naturalHeight>0 && el.alt.length>20');img.scroll_into_view_if_needed();img.screenshot(path=str(out/f'{name}-{i+1}.png'))
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.get_by_role('link',name='Return to the beginning').click();assert p.evaluate('scrollY')<5
  assert not errors and not [u for u in req if not u.startswith('data:')],(errors,req)
  print(name,'4 decoded plates, alt text, no overflow, return link, no external requests or page errors')
  c.close()
 b.close()

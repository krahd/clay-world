from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]; score=json.loads((p/'score.json').read_text()); rows=[r for m in score['movements'] for r in m]; data=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,width,height in [('desktop',1280,850),('portrait',390,844),('narrow',320,640)]:
  c=b.new_context(viewport={'width':width,'height':height},has_touch=name!='desktop',is_mobile=name!='desktop',device_scale_factor=1,offline=True)
  pg=c.new_page(); errors=[];req=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:req.append(r.url));pg.set_content(data)
  assert pg.locator('h1').inner_text()==score['title']
  assert pg.locator('.movement').count()==4
  loc=pg.locator('.line p');assert loc.count()==len(rows)
  for i,(who,line,wait) in enumerate(rows):
   assert loc.nth(i).text_content()==score['speakers'][who]+': '+line
   assert loc.nth(i).is_visible()
  bounds=pg.locator('.line p').evaluate_all('(els)=>els.map(e=>{let r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})')
  assert all(x[0]>=0 and x[2]<=width+1 for x in bounds)
  assert all(bounds[i][3]<=bounds[i+1][1]+1 for i in range(len(bounds)-1))
  assert max(bounds[i][0] for i,r in enumerate(rows) if r[0]=='a') < min(bounds[i][0] for i,r in enumerate(rows) if r[0]=='b')
  assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth')
  pg.screenshot(path=str(out/(name+'-opening.png')))
  pg.locator('.movement').nth(2).scroll_into_view_if_needed();pg.screenshot(path=str(out/(name+'-third.png')))
  pg.locator('footer').scroll_into_view_if_needed();pg.screenshot(path=str(out/(name+'-ending.png')))
  pg.get_by_role('link',name='Return to the beginning').click();assert pg.evaluate('scrollY')<5
  assert not errors and not req,(errors,req)
  print(name, '34 lines, order, distinct speaker positions, no overlap/overflow, return link, no requests or page errors')
  c.close()
 b.close()

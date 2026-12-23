from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
p=Path(__file__).resolve().parents[1];score=json.loads((p/'score.json').read_text()); rows=[r for m in score['movements'] for r in m]; out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,width,height in [('desktop',1280,850),('portrait',390,844),('narrow',320,640)]:
  c=b.new_context(viewport={'width':width,'height':height},has_touch=name!='desktop',is_mobile=name!='desktop',device_scale_factor=1,offline=True)
  pg=c.new_page(); errors=[]; req=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:req.append(r.url));pg.set_content(Path(sys.argv[1]).read_text());
  for side in ('a','b','a'):
   btn=pg.locator('#'+side);btn.focus();pg.keyboard.press('Enter') if name=='desktop' else btn.tap();
   visible=pg.locator('article:visible');assert visible.count()==1;assert visible.get_attribute('id')=='reading-'+side
   assert btn.get_attribute('aria-pressed')=='true'
   assert visible.locator('.utterance').all_text_contents()==[r[1] for r in rows if r[0]==side]
   assert visible.locator('.silence').count()==len([r for r in rows if r[0]!=side]);assert visible.locator('.part').count()==4
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
   pg.screenshot(path=str(out/f'{name}-{side}-opening.png'))
   visible.locator('.part').nth(2).scroll_into_view_if_needed();pg.screenshot(path=str(out/f'{name}-{side}-third.png'))
   pg.locator('footer').scroll_into_view_if_needed();pg.get_by_role('link',name='Return to the beginning').click();assert pg.evaluate('scrollY')<5
  assert not errors and not req,(errors,req)
  print(name,'both readings, exact text and complementary omissions, keyboard/touch selection, return, offline, no overflow');c.close()
 b.close()

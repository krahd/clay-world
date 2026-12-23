from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
result=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for mobile in (False,True):
  c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},is_mobile=mobile,has_touch=mobile,offline=True);page=c.new_page();errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(html,wait_until='load');s=page.locator('#surface');page.wait_for_function("document.querySelector('#surface').dataset.dose !== undefined");prefix='portrait' if mobile else 'desktop'
  page.screenshot(path=out/f'{prefix}-initial.png');r=s.bounding_box();x=r['x']+.68*r['width'];y=r['y']+.62*r['height']
  if mobile:page.touchscreen.tap(x,y)
  else:
   page.mouse.move(x-60,y-30);page.mouse.down();page.mouse.move(x,y,steps=5);page.mouse.up()
   s.focus();page.keyboard.press('ArrowRight');assert float(s.get_attribute('data-x'))>.40
  # Bounded model-time acceleration for the exposure comparison, not wall time.
  before=float(s.get_attribute('data-dose'));page.evaluate('for(let i=0;i<75;i++)tick(m,1);draw()');after=float(s.get_attribute('data-dose'));assert after>before
  page.evaluate('document.activeElement.blur()');page.screenshot(path=out/f'{prefix}-exposed.png');page.locator('#lamp').click();assert s.get_attribute('data-lamp')=='false';frozen=s.get_attribute('data-dose');page.wait_for_timeout(350);assert s.get_attribute('data-dose')==frozen
  page.screenshot(path=out/f'{prefix}-dark.png');page.locator('#renew').click();page.locator('#lamp').click();assert float(s.get_attribute('data-dose'))<after*.08
  assert not errors and not requests,(errors,requests);result.append({'viewport':prefix,'before':before,'after':after,'darknessFrozen':True,'reset':True,'errors':errors,'requests':requests});c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(result,indent=2));print(result)

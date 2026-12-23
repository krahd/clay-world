from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
build=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 for mode,mobile in [('uniform',False),('weighted',True)]:
  if len(sys.argv)>3 and mode!=sys.argv[3]:continue
  c=b.new_context(viewport={'width':390 if mobile else 1200,'height':844 if mobile else 850},has_touch=mobile,is_mobile=mobile,offline=True,reduced_motion='reduce');page=c.new_page();errs=[];net=[]
  page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content((build/f'absence-{mode}.html').read_text(),wait_until='load');button=page.locator('#play');img=page.locator('#object');img.evaluate('(el)=>el.decode()');assert page.evaluate('frame')==0
  page.screenshot(path=str(out/f'{mode}-body.png'));page.wait_for_timeout(300);assert page.evaluate('elapsed')==0
  if mobile:button.tap()
  else:button.focus();page.keyboard.press('Enter')
  page.wait_for_function('frame>=15');button.click();before=page.evaluate('[frame,elapsed]');page.wait_for_timeout(350);assert page.evaluate('[frame,elapsed]')==before
  img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{mode}-paused.png'));button.click();page.wait_for_function('frame>=40');img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{mode}-middle.png'))
  page.wait_for_function('elapsed===18',timeout=22000);assert page.evaluate('frame')==80;assert button.inner_text()=='Again';img.evaluate('(el)=>el.decode()');page.screenshot(path=str(out/f'{mode}-cast.png'))
  page.wait_for_timeout(200);assert page.evaluate('frame')==80;button.click();page.wait_for_timeout(200);assert page.evaluate('frame')==0;button.click();assert not errs and not net,(errs,net);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  results.append({'mode':mode,'mobile':mobile,'pause_frame':before[0],'pause_elapsed':before[1],'completed':True,'replay':True,'errors':errs,'network':net});(out/f'{mode}.json').write_text(json.dumps(results[-1],indent=2));c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
html=Path(sys.argv[1]).read_text().replace('</script>','\nwindow.advance=(n)=>{step(n);draw();};\n</script>',1)
out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for mobile in [False,True]:
  for mode in (['idle','water'] if not mobile else ['water']):
   c=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1100,'height':850},offline=True,reduced_motion='reduce',has_touch=mobile,is_mobile=mobile);pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.set_content(html,wait_until='load');pg.wait_for_function('typeof window.advance==="function"');host=pg.locator('#surface');r=host.bounding_box();prefix=('mobile-' if mobile else '')+mode
   pg.screenshot(path=out/f'{prefix}-0.png')
   pg.evaluate('window.advance(240)')
   if mode=='water':
    x=r['x']+r['width']*.30;y=r['y']+r['height']*.48
    if mobile:pg.touchscreen.tap(x,y)
    else:
     pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+r['width']*.17,y+r['height']*.1,steps=6);pg.mouse.up();host.focus();pg.keyboard.press('Enter')
    assert int(host.get_attribute('data-marks'))>0
   pg.screenshot(path=out/f'{prefix}-8.png');pg.evaluate('window.advance(1560)');pg.screenshot(path=out/f'{prefix}-60.png');assert not errors and not requests,(errors,requests)
   results.append({'mode':prefix,'renderer':host.get_attribute('data-renderer'),'marks':host.get_attribute('data-marks'),'broken':host.get_attribute('data-broken'),'parts':host.get_attribute('data-parts'),'time':host.get_attribute('data-time'),'errors':errors,'requests':requests})
   pg.locator('#renew').click();assert host.get_attribute('data-marks')=='0';c.close()
 b.close()
(out/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

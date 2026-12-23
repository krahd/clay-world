from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
html=Path(sys.argv[1]).read_text().replace('</script>','\nwindow.studyAdvance=(n)=>{step(n);draw();};\n</script>',1)
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True);results=[]
 for mode in ['idle','water']:
  c=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce');pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
  pg.set_content(html,wait_until='load');pg.wait_for_function('typeof window.studyAdvance==="function"');host=pg.locator('#surface');r=host.bounding_box()
  pg.screenshot(path=out/f'{mode}-0.png');prev=0
  for seconds in [4,12,20,32,60]:
   pg.evaluate('(n)=>window.studyAdvance(n)',(seconds-prev)*30);prev=seconds
   if mode=='water' and seconds in [4,12,20]:
    pg.mouse.move(r['x']+r['width']*.26,r['y']+r['height']*.32);pg.mouse.down()
    import math
    for i in range(30):pg.mouse.move(r['x']+r['width']*(.26+.46*i/29),r['y']+r['height']*(.32+.33*i/29+.13*math.sin(i/29*math.pi)))
    pg.mouse.up()
   pg.screenshot(path=out/f'{mode}-{seconds}.png')
  results.append({'mode':mode,'renderer':host.get_attribute('data-renderer'),'seconds':host.get_attribute('data-time'),'marks':host.get_attribute('data-marks'),'broken':host.get_attribute('data-broken'),'errors':errors,'requests':requests});assert not errors and not requests;c.close()
 b.close();(out/'sequence.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

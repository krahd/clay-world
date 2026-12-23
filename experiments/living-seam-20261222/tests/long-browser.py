from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text().replace('</script>','\nwindow.studyAdvance=(n)=>{step(n);draw();};\n</script>',1)
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 records=[]
 for mode in ['idle','incision']:
  c=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce');pg=c.new_page();errors=[];http=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
  pg.set_content(html,wait_until='load');pg.wait_for_function('typeof window.studyAdvance==="function"');h=pg.locator('#surface');r=h.bounding_box()
  if mode=='incision':
   pg.mouse.move(r['x']+r['width']*.275,r['y']+r['height']*.6);pg.mouse.down();pg.mouse.move(r['x']+r['width']*.75,r['y']+r['height']*.425,steps=45);pg.mouse.up()
  pg.screenshot(path=out/f'{mode}-0.png');prev=0
  for seconds in [10,30,60,180,300]:
   pg.evaluate('(n)=>window.studyAdvance(n)',(seconds-prev)*30);prev=seconds;pg.screenshot(path=out/f'{mode}-{seconds}.png')
  records.append(dict(mode=mode,renderer=h.get_attribute('data-renderer'),seconds=h.get_attribute('data-time'),marks=h.get_attribute('data-marks'),errors=errors,http=http));assert not errors and not http;c.close()
 b.close();(out/'long.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))

from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for name,w,h in [('desktop',1280,900),('touch',390,844),('narrow',320,640)]:
  ctx=browser.new_context(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',offline=True)
  page=ctx.new_page();requests=[];errors=[]
  page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html,wait_until='load');page.evaluate('Promise.all(images.map(x=>x.decode()))');page.wait_for_function('canvases.every(c=>c.getAttribute("aria-label"))')
  page.screenshot(path=str(out/(name+'-room.png')),full_page=True)
  c=page.locator('canvas').nth(2);c.scroll_into_view_if_needed();r=c.bounding_box();x=r['x']+r['width']*.92;y=r['y']+r['height']*.76
  if name=='desktop':page.mouse.click(x,y)
  else:page.touchscreen.tap(x,y)
  assert page.evaluate('pos[2][0]===420 && pos[2][1]===280')
  assert page.evaluate('pos[0][0]===210')
  c.focus();c.press('ArrowLeft');assert page.evaluate('pos[2][0]===378')
  page.get_by_role('button',name='What was kept').click();page.screenshot(path=str(out/(name+'-kept.png')),full_page=True)
  page.evaluate('window.keptPixels=canvases.map(c=>c.getContext("2d").getImageData(0,0,840,560).data)')
  page.get_by_role('button',name='What was left out').click();page.screenshot(path=str(out/(name+'-omitted.png')),full_page=True)
  evidence=page.evaluate('''()=>{let checked=0,wrong=0;for(let i=0;i<4;i++){const c=document.createElement('canvas');c.width=840;c.height=560;let cx=c.getContext('2d');cx.drawImage(images[i],0,0);const orig=cx.getImageData(0,0,840,560).data,omit=canvases[i].getContext('2d').getImageData(0,0,840,560).data,keep=keptPixels[i];const [x0,y0]=pos[i];for(let y=0;y<560;y++)for(let x=0;x<840;x++){const j=(y*840+x)*4;const inside=x>=x0&&x<x0+420&&y>=y0&&y<y0+280;const src=inside?keep:omit,blank=inside?omit:keep;if(src[j]!==orig[j]||src[j+1]!==orig[j+1]||src[j+2]!==orig[j+2]||blank[j]!==238||blank[j+1]!==234||blank[j+2]!==224)wrong++;checked++;}}return {checked,wrong}}''')
  assert evidence['wrong']==0,evidence
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.get_by_role('button',name='Reset').click();assert page.evaluate('mode==="full"&&pos.every((p,i)=>p.join()===M.defaults[i].join())');assert not requests and not errors
  results.append({'profile':name,'viewport':[w,h],'click_or_touch':True,'keyboard':True,'reset':True,'no_overflow':True,'pixel_complement':evidence,'http_requests':len(requests),'page_errors':len(errors)})
  ctx.close()
 browser.close()
(out/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);name=sys.argv[3]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 opts={'viewport':{'width':1100,'height':800}} if name=='desktop' else {'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1}
 c=b.new_context(offline=True,**opts);page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html);page.wait_for_function('ready');cv=page.locator('#work');box=cv.bounding_box();x=box['x']+.25*box['width'];z=box['x']+.75*box['width'];y=box['y']+.5*box['height']
 def sample():return page.evaluate('''()=>({clock:state.clock,left:state.offset[200*640+160],right:state.offset[200*640+480],sum:state.offset.reduce((a,b)=>a+b,0),leftPixels:[...ctx.getImageData(158,198,5,5).data],rightPixels:[...ctx.getImageData(478,198,5,5).data]})''')
 page.screenshot(path=str(out/f'{name}-initial.png'))
 if name=='desktop':page.mouse.move(x,y);page.mouse.down();page.mouse.move(z,y,steps=5)
 else:
  touch=c.new_cdp_session(page);touch.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});touch.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':z,'y':y}]})
 page.wait_for_function('active && active.to.x>.7');page.wait_for_timeout(150);a=sample();page.wait_for_timeout(4300);v=sample();page.screenshot(path=str(out/f'{name}-transfer.png'))
 if name=='desktop':page.mouse.up()
 else:touch.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 page.wait_for_function('active===null');r=sample();page.wait_for_timeout(650);s=sample();assert v['left']-a['left'] < -2;assert v['right']-a['right']>2;assert abs(v['sum'])<1e-6;assert max(abs(i-j) for i,j in zip(a['leftPixels'],v['leftPixels']))<=2;assert sum(abs(i-j) for i,j in zip(a['rightPixels'],v['rightPixels']))>50;assert r['left']==s['left'] and r['right']==s['right'];assert r['clock']!=s['clock'];cv.focus();page.keyboard.down('Space');page.wait_for_timeout(600);page.keyboard.up('Space');assert sample()['right']>s['right'];page.locator('#pause').click();u=sample();page.wait_for_timeout(250);assert sample()==u;page.locator('#reset').click();assert sample()['clock']==0 and sample()['sum']==0;assert not errors and not requests,(errors,requests)
 result={'device':name,'source_elapsed_delta':(v['clock']-a['clock']+36)%36+v['left']-a['left'],'destination_elapsed_delta':(v['clock']-a['clock']+36)%36+v['right']-a['right'],'offset_sum':v['sum'],'source_max_pixel_delta':max(abs(i-j) for i,j in zip(a['leftPixels'],v['leftPixels'])),'destination_pixel_delta_sum':sum(abs(i-j) for i,j in zip(a['rightPixels'],v['rightPixels'])),'persistent_offsets':True,'keyboard_pause_reset':True,'errors':errors,'requests':requests};(out/f'{name}-receipt.json').write_text(json.dumps(result,indent=2));print(result);b.close()

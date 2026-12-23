from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,math
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':800})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  if len(sys.argv)>3 and name!=sys.argv[3]:continue
  c=b.new_context(offline=True,**opts);page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load');page.wait_for_function('ready');cv=page.locator('#work');box=cv.bounding_box();x=box['x']+.5*box['width'];y=box['y']+.5*box['height'];
  def sample():return page.evaluate('''()=>({clock:state.clock,lag:state.lag[200*640+320],phase:M.phase(state,200*640+320),far:M.phase(state,0),center:[...ctx.getImageData(318,198,5,5).data],corner:[...ctx.getImageData(8,8,5,5).data]})''')
  page.screenshot(path=str(out/f'{name}-initial.png'))
  if name=='desktop':page.mouse.move(x,y);page.mouse.down()
  else:
   touch=c.new_cdp_session(page);touch.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
  page.wait_for_function('active!==null');page.wait_for_timeout(150);a=sample();page.wait_for_timeout(4400);z=sample();page.screenshot(path=str(out/f'{name}-held.png'))
  if name=='desktop':page.mouse.up()
  else:touch.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  page.wait_for_function('active===null');r=sample();page.wait_for_timeout(950);s=sample();
  assert z['lag']-a['lag']>2.0,(a,z);assert abs((z['phase']-a['phase']+36)%72-36)<.003;assert abs(z['far']-a['far'])>4;assert max(abs(u-v) for u,v in zip(a['center'],z['center']))<=1;assert sum(abs(u-v) for u,v in zip(a['corner'],z['corner']))>50;assert abs(r['lag']-s['lag'])<1e-6;assert abs(r['phase']-s['phase'])>.5
  cv.focus();page.keyboard.down('Space');page.wait_for_timeout(700);page.keyboard.up('Space');assert sample()['lag']>s['lag']+.3
  page.locator('#pause').click();u=sample();page.wait_for_timeout(300);assert sample()==u;page.locator('#reset').click();assert sample()['lag']==0 and sample()['clock']==0
  assert not errors and not requests,(errors,requests)
  results[name]={'hold_seconds':z['lag']-a['lag'],'held_center_max_channel_delta':max(abs(u-v) for u,v in zip(a['center'],z['center'])),'moving_corner_channel_delta_sum':sum(abs(u-v) for u,v in zip(a['corner'],z['corner'])),'persistent_delay':True,'keyboard_pause_reset':True,'errors':errors,'requests':requests};(out/f'{name}-receipt.json').write_text(json.dumps(results[name],indent=2));c.close()
 if len(sys.argv)==3 or sys.argv[3]=='reduced':
  c=b.new_context(offline=True,reduced_motion='reduce');page=c.new_page();page.set_content(html);page.wait_for_function('ready');assert page.locator('#pause').inner_text()=='Continue';page.wait_for_timeout(200);assert page.evaluate('state.clock')==0;c.close();results['reduced_motion']=True;(out/'reduced-receipt.json').write_text(json.dumps({'reduced_motion':True}))
 b.close()
print(json.dumps(results))

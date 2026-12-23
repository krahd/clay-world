from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':800})),('portrait',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  c=b.new_context(offline=True,**opts);page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load');cv=page.locator('canvas');page.wait_for_function('cv.dataset.coupling');page.screenshot(path=str(out/f'{name}-far.png'));page.locator('#begin').click();page.wait_for_function('active && audio.state==="running"');page.evaluate('window.testAnalyser=audio.createAnalyser();testAnalyser.fftSize=32768;testAnalyser.smoothingTimeConstant=0;master.connect(testAnalyser)');page.wait_for_timeout(1000)
  def sample():return page.evaluate('''()=>{let a=new Float32Array(testAnalyser.fftSize);testAnalyser.getFloatTimeDomainData(a);let z=new Float32Array(testAnalyser.frequencyBinCount);testAnalyser.getFloatFrequencyData(z);let peaks=[];for(let i=1;i<z.length-1;i++)if(z[i]>z[i-1]&&z[i]>z[i+1]&&z[i]>-90)peaks.push([i*audio.sampleRate/testAnalyser.fftSize,z[i]]);return {coupling:Number(cv.dataset.coupling),frequencies:JSON.parse(cv.dataset.frequencies),rms:Math.sqrt(a.reduce((s,v)=>s+v*v,0)/a.length),peaks:peaks.slice(0,30)}}''')
  far=sample();box=cv.bounding_box();x=box['x']+535*box['width']/800;y=box['y']+250*box['height']/500;end=x-100*box['width']/800
  if name=='desktop':page.mouse.move(x,y);page.mouse.down();page.mouse.move(end,y,steps=12);page.mouse.up()
  else:
   s=c.new_cdp_session(page);s.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});s.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':end,'y':y}]});s.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  page.wait_for_function('Number(cv.dataset.coupling)>.6');page.wait_for_timeout(1200);near=sample();assert near['rms']>.005 and far['rms']>.005;assert near['frequencies'][1]-near['frequencies'][0]>10;assert all(any(abs(pk[0]-f)<2 for pk in near['peaks']) for f in near['frequencies']),(near['peaks'],near['frequencies']);page.screenshot(path=str(out/f'{name}-near.png'));cv.focus();page.keyboard.press('ArrowDown');assert float(cv.get_attribute('data-y'))>0;page.locator('#reset').click();assert abs(float(cv.get_attribute('data-coupling'))-far['coupling'])<1e-8;page.locator('#begin').click();page.wait_for_timeout(1400);assert sample()['rms']<.0001;assert not errors and not requests,(errors,requests);results[name]={'far':far,'near':near,'reset':True,'silence':True,'errors':errors,'requests':requests};c.close()
 b.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

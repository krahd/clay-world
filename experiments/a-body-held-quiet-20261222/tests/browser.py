from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);results={}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for name,opts in [('desktop',dict(viewport={'width':1100,'height':830})),('mobile',dict(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1))]:
  c=browser.new_context(offline=True,reduced_motion='reduce',**opts);page=c.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load');page.wait_for_function("document.querySelector('canvas').dataset.playing==='false'");page.screenshot(path=str(out/f'{name}-initial.png'));page.locator('#begin').click();page.wait_for_function("document.querySelector('canvas').audioLevel>.002");page.wait_for_timeout(300);before=page.evaluate('Number(cv.dataset.energy)');rms=page.evaluate('cv.audioLevel');b=page.locator('canvas').bounding_box();x=b['x']+b['width']*.75;y=b['y']+b['height']*.5
  if name=='desktop':page.mouse.move(x,y);page.mouse.down()
  else:
   s=c.new_cdp_session(page);s.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
  page.wait_for_function("cv.dataset.held==='true'");page.wait_for_timeout(1400);held=page.evaluate('Number(cv.dataset.energy)');held_rms=page.evaluate('cv.audioLevel');assert held_rms<rms*.8,(held_rms,rms);assert held<before*.65,(held,before);page.screenshot(path=str(out/f'{name}-held.png'))
  if name=='desktop':page.mouse.up()
  else:s.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  page.wait_for_function("cv.dataset.held==='false'");page.wait_for_timeout(1800);after=page.evaluate('Number(cv.dataset.energy)');assert after>held*1.4,(after,held);page.screenshot(path=str(out/f'{name}-released.png'));page.locator('#mute').click();page.wait_for_timeout(650);assert page.evaluate('cv.audioLevel')<.0003;page.locator('#mute').click();page.wait_for_function('cv.audioLevel>.002');page.locator('#begin').click();page.wait_for_function("cv.dataset.playing==='false'");t=page.evaluate('time');page.wait_for_timeout(650);assert page.evaluate('time')==t;assert page.evaluate('cv.audioLevel')<.0003
  if name=='desktop':page.locator('canvas').focus();page.keyboard.press('ArrowRight');page.keyboard.press('Space');page.wait_for_function("cv.dataset.held==='true'");page.keyboard.press('Space');page.wait_for_function("cv.dataset.held==='false'")
  assert not errors and not requests,(errors,requests);results[name]={'baseline_energy':before,'held_energy':held,'released_energy':after,'baseline_audio_rms':rms,'held_audio_rms':held_rms,'errors':errors,'requests':requests};c.close()
 browser.close()
(out/'browser.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

"""Run with Chromium sandbox enabled as an unprivileged user. No external network."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib,time
html=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);device=sys.argv[3] if len(sys.argv)>3 else 'desktop';full=device=='full'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 opts={'viewport':{'width':1140,'height':820}} if device!='portrait' else {'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1}
 c=b.new_context(offline=True,reduced_motion='no-preference' if full else 'reduce',**opts);page=c.new_page();errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('https:','http:')) else None)
 page.set_content(html.read_text(),wait_until='load',timeout=30000);page.wait_for_function("document.querySelector('canvas').dataset.frame==='0'",timeout=30000)
 def state():return page.locator('canvas').get_attribute('data-frame')
 def snap(label):
  page.screenshot(path=str(out/f'{device}-{label}.png'));return hashlib.sha256(page.locator('canvas').evaluate('(c)=>c.toDataURL()').encode()).hexdigest()
 def seek(t,i):
  page.locator('#seek').evaluate('(s,v)=>{s.value=v;s.dispatchEvent(new Event("input",{bubbles:true}))}',t);page.wait_for_function('(i)=>document.querySelector("canvas").dataset.frame===String(i)',arg=i)
 initial=snap('initial')
 if full:
  start=time.monotonic();page.wait_for_function("document.querySelector('#toggle').textContent==='Replay'",timeout=78000);page.wait_for_function("document.querySelector('canvas').dataset.frame==='143'");final=snap('end');duration=time.monotonic()-start;assert initial!=final and duration>=60
  page.wait_for_timeout(500);assert state()=='143';receipt={'duration_after_initial_capture':duration,'ordinary_time_endpoint':True}
 else:
  assert page.locator('#toggle').inner_text()=='Play';seek(24,16);middle=snap('middle');seek(68,143);final=snap('end');assert len({initial,middle,final})==3
  page.locator('#restart').click();page.wait_for_function("document.querySelector('canvas').dataset.frame==='0'");page.wait_for_timeout(800);assert float(page.locator('canvas').get_attribute('data-time'))>.4
  page.locator('#toggle').click();t=page.locator('canvas').get_attribute('data-time');page.wait_for_timeout(250);assert page.locator('canvas').get_attribute('data-time')==t
  page.locator('#toggle').focus();page.keyboard.press('Space');assert page.locator('#toggle').inner_text()=='Pause';page.locator('#toggle').click()
  assert page.locator('canvas').bounding_box()['width']<=opts['viewport']['width']
  receipt={'reduced_motion':True,'seek_restart_pause_keyboard':True,'middle_sha256_of_data_url':middle}
 assert not errs and not req,(errs,req)
 receipt.update({'device':device,'initial_sha256_of_data_url':initial,'final_sha256_of_data_url':final,'page_errors':errs,'external_requests':req,'direct_file':False});(out/f'{device}-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt));b.close()

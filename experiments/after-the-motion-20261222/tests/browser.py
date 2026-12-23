from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);name=sys.argv[3] if len(sys.argv)>3 else 'desktop'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 opts={'viewport':{'width':1140,'height':820}} if name=='desktop' else {'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1}
 c=b.new_context(offline=True,reduced_motion='reduce',**opts);page=c.new_page();errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url));page.set_content(html,wait_until='load');page.wait_for_function('ready');assert page.locator('#play').inner_text()=='Play';
 def scene(t,coherent=False):
  return page.evaluate('''([t,coherent])=>{draw(t,coherent);return canvas.toDataURL()}''',[t,coherent])
 def capture(t,label,coherent=False):
  d=scene(t,coherent);page.screenshot(path=str(out/f'{name}-{label}.png'));return hashlib.sha256(d.encode()).hexdigest()
 a=capture(0,'rest');capture(6.9,'motion');capture(26,'after');cmp=capture(27,'coherent',True);z=capture(44,'end');assert a!=z;assert cmp==z;assert scene(27)!=scene(27,True)
 # Actual playback, pause and restart rather than only static sampling.
 page.locator('#play').click();page.wait_for_timeout(1200);assert page.evaluate('t')>.75;page.locator('#play').click();t=page.evaluate('t');page.wait_for_timeout(250);assert page.evaluate('t')==t;page.locator('#restart').click();assert page.evaluate('t')==0;assert page.evaluate('!running');page.locator('#play').focus();page.keyboard.press('Space');assert page.evaluate('running');page.locator('#play').click();assert not errs and not req,(errs,req)
 receipt={'device':name,'initial_canvas_sha256_of_data_url':a,'final_canvas_sha256_of_data_url':z,'coherent_rest_equals_final':True,'delayed_shadow_differs':True,'reduced_motion':True,'play_pause_reset_keyboard':True,'requests':req,'page_errors':errs};(out/f'{name}-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt));b.close()

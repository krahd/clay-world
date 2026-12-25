import sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]) if len(sys.argv)>2 else None
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(1100,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1);errs=[];requests=[]
  page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html,wait_until='load')
  def seek(n):
   page.locator('#view').evaluate('(el,n)=>{el.value=n;el.dispatchEvent(new Event("input"))}',n);page.locator('#work').evaluate('el=>el.decode()');return page.locator('#work').get_attribute('src')
  mid=seek(20);a=seek(0);z=seek(40);assert len({mid,a,z})==3 and seek(20)==mid
  assert page.locator('#work').evaluate('el=>el.naturalWidth')==840
  page.locator('#view').focus();page.keyboard.press('Home');assert page.locator('#view').input_value()=='0';page.keyboard.press('End');assert page.locator('#view').input_value()=='40'
  seek(20);box=page.locator('#work').bounding_box();page.mouse.move(box['x']+box['width']*.35,box['y']+box['height']*.5);page.mouse.down();page.mouse.move(box['x']+box['width']*.75,box['y']+box['height']*.5,steps=5);page.mouse.up();assert int(page.locator('#view').input_value())>=35
  seek(20);page.locator('#view').blur();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and not requests
  if out:out.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(out/f'{w}-mid.png'))
  print(w,h,'PASS exact seek/revisit, keyboard endpoints, no page errors, network or overflow')
  page.close()
 b.close()

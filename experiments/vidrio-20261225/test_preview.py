"""Optional local smoke test: playwright, system Chromium, Pillow."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import sys, hashlib
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(1100,740),(375,667)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
  page.set_content(html)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.get_by_role('button',name='Ver',exact=True).click();page.wait_for_timeout(250)
  page.get_by_role('button',name='Pausa').click();t=page.evaluate('time');assert t>0
  page.wait_for_timeout(100);assert page.evaluate('time')==t
  page.get_by_role('button',name='Volver').click();assert page.evaluate('time')==0
  page.get_by_role('button',name='Ver',exact=True).click();page.evaluate('time=71.98');page.wait_for_timeout(200)
  assert page.get_by_role('button',name='Repetir').is_visible()
  page.get_by_role('button',name='Repetir').click();page.get_by_role('button',name='Pausa').click();assert page.evaluate('time')<1
  hashes=[]
  for t in (12,26,37,53,64):
   page.evaluate(f'render({t})');hashes.append(page.evaluate('cv.toDataURL()'))
   if w==1100: page.locator('canvas').screenshot(path=str(out/f'frame-{t}.png'))
  assert len(set(hashes))==5
  page.evaluate('render(37)');assert page.evaluate('cv.toDataURL()')==hashes[2]
  assert not errors and not requests,(errors,requests)
  page.close();print(f'{w}x{h}: controls, sampled frames, deterministic rendering, no overflow, errors or requests')
 b.close()
frames=[Image.open(out/f'frame-{t}.png').convert('RGB') for t in (12,37,53,64)]
image=Image.new('RGB',(1000,610))
for i,im in enumerate(frames):image.paste(im.resize((500,305)),(i%2*500,i//2*305))
image.save(out/'contact.png')

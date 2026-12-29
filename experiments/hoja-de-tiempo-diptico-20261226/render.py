from pathlib import Path
from playwright.sync_api import sync_playwright
import base64
root=Path(__file__).resolve().parent
src=root
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu'])
 page=b.new_page()
 page.set_content((src/'render.html').read_text(),timeout=90000)
 assert page.evaluate('count')==350
 for n,canvas in [('I','canvas'),('II','canvas2')]:
  data=page.evaluate(f'{canvas}.toDataURL("image/png")')
  (src/f'{n}.png').write_bytes(base64.b64decode(data.split(',',1)[1]))
 b.close()

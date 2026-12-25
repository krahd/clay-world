"""Optional Chromium layout test; install Playwright separately."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
html=Path(sys.argv[1]).read_text(encoding='utf-8'); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); print('Chromium',b.version)
    for w,h in [(1440,900),(1024,768),(390,844),(320,640)]:
        page=b.new_page(viewport={'width':w,'height':h},offline=True);errors=[]; requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:requests.append(q.url))
        page.set_content(html);page.locator('svg').wait_for();box=page.locator('svg').bounding_box()
        assert box and box['width']>0 and abs(box['height']/box['width']-.75)<.002
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.evaluate("document.documentElement.scrollHeight <= innerHeight")
        assert page.locator('svg').get_attribute('aria-labelledby')=='title desc'
        assert page.locator('h1').inner_text()=='Medianera'
        assert not errors and not requests,(errors,requests)
        page.screenshot(path=str(out/f'{w}x{h}.png'),full_page=True);print(f'PASS {w}x{h}: artwork {box["width"]:.1f} x {box["height"]:.1f}, no overflow or external requests')
        page.close()
    b.close()

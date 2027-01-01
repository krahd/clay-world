from playwright.sync_api import sync_playwright
from pathlib import Path
import json
import sys
p=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else p/"original.html"
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(1280,1000),(900,900),(700,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
  errors=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  page.set_content(source.read_text())
  def spans():
   return page.locator('.sheet').evaluate_all('ss=>ss.map(s=>[...s.querySelectorAll(".line span")].map(e=>[e.textContent,e.className]))')
  expected=spans()
  def geom(i):
   return page.locator('.sheet').nth(i).evaluate('s=>{let r=s.getBoundingClientRect();return [...s.querySelectorAll(".line span")].map(e=>{let q=e.getBoundingClientRect();return [q.x-r.x,q.y-r.y,q.width,q.height]})}')
  orig=[geom(i) for i in range(2)]
  page.set_content((p/'candidate.html').read_text()); assert spans()==expected
  assert page.locator('.sheet').nth(0).is_visible() and not page.locator('.sheet').nth(1).is_visible()
  g0=geom(0); page.screenshot(path=str(p/f'first-{w}.png'),full_page=True)
  page.locator('#turn').focus();page.keyboard.press('Enter');assert page.locator('.sheet').nth(1).is_visible() and not page.locator('.sheet').nth(0).is_visible()
  g1=geom(1);page.screenshot(path=str(p/f'second-{w}.png'),full_page=True)
  page.locator('#turn').click();assert page.locator('.sheet').nth(0).is_visible() and not page.locator('.sheet').nth(1).is_visible()
  maxdiff=max(abs(a-b) for old,new in zip(orig,[g0,g1]) for u,v in zip(old,new) for a,b in zip(u,v));assert maxdiff<.1,maxdiff
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  results.append({'viewport':[w,h],'max_relative_span_geometry_difference_css_px':maxdiff,'text_and_transfer_flags_identical':True,'keyboard_turn_and_pointer_return':True,'horizontal_overflow':False,'page_errors':errors})
  page.close()
 b.close()
(p/'evidence.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))

from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True,headless=True,args=['--disable-dev-shm-usage'])
 for name,options in [('desktop',{'viewport':{'width':1280,'height':850}}),('portrait',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1}),('narrow',{'viewport':{'width':320,'height':700},'is_mobile':True,'has_touch':True,'device_scale_factor':1})]:
  ctx=b.new_context(**options,offline=True,reduced_motion='reduce');page=ctx.new_page();errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('https:','http:')) else None)
  page.set_content(html);anchors=page.locator('.anchor');assert anchors.count()==5
  def coords():return anchors.evaluate_all('(els)=>els.map(e=>{const r=e.getBoundingClientRect();return [r.x+scrollX,r.y+scrollY,r.width,r.height]})')
  original=coords();page.screenshot(path=str(out/f'{name}-record.png'),full_page=True)
  if name!='desktop':page.locator('#turn').tap()
  else:page.locator('#turn').focus();page.keyboard.press('Enter')
  assert page.locator('#sheet').get_attribute('data-side')=='impression';assert page.locator('#page-number').inner_text()=='02 / 02';assert 'signature but not the name' in page.locator('#rows').inner_text();second=coords()
  shift=max(abs(a-b) for row1,row2 in zip(original,second) for a,b in zip(row1,row2));page.screenshot(path=str(out/f'{name}-impression.png'),full_page=True)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert page.locator('#turn').evaluate('(e)=>e.getBoundingClientRect().height>=44');page.locator('#turn').click();assert coords()==original;assert page.locator('#sheet').get_attribute('data-side')=='record'
  page.locator('summary').click();assert page.locator('article p').count()==10;assert not errors and not requests
  results.append({'profile':name,'max_anchor_shift_px':shift,'network_requests':requests,'page_errors':errors,'full_transcript_statements':10});ctx.close()
 b.close()
(out/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results));assert all(r['max_anchor_shift_px']<.1 for r in results),results

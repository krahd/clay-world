from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
p=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
source=Path(__file__).resolve().parents[1]; score=json.loads((source/'score.json').read_text());results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for name,w,h in [('desktop',1280,850),('portrait',390,844),('narrow',320,640)]:
  context=browser.new_context(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',offline=True)
  page=context.new_page();requests=[];errors=[]
  page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(p.read_text(),wait_until='load'); page.evaluate('Promise.all([...document.images].map(x=>x.decode()))')
  assert page.locator('figure').count()==4
  assert page.locator('figcaption p').all_text_contents()==[x['text'] for x in score['plates']]
  assert page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.naturalWidth===840&&x.naturalHeight===560&&x.alt.length>20)')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path=str(out/(name+'-opening.png')))
  page.locator('#plate-3').scroll_into_view_if_needed();page.screenshot(path=str(out/(name+'-third.png')))
  page.locator('footer a').click();assert page.evaluate('scrollY')<100
  assert not requests and not errors
  results.append({'profile':name,'viewport':[w,h],'images_decoded':4,'captions_match':True,'no_horizontal_overflow':True,'return_link':True,'http_requests':len(requests),'page_errors':len(errors)})
  context.close()
 browser.close()
(out/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))

from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
result=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 for name in ('baseline','light-wear','light-wear-soft'):
  if not (root/f'{name}.html').exists():continue
  ctx=b.new_context(viewport={'width':1100,'height':850},offline=True);page=ctx.new_page();errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content((root/f'{name}.html').read_text());page.evaluate('m.on=false;draw();');page.screenshot(path=out/f'{name}-initial.png')
  for order in ['AB','BA']:
   values=page.evaluate('''(order)=>{reset(m);const points={A:[-.22,-.1],B:[.22,.1]};for(const k of order){move(m,...points[k]);for(let i=0;i<30;i++)tick(m,1)}m.on=false;draw();lamp.textContent='Relight';lamp.setAttribute('aria-pressed','false');return {total:m.total,time:m.time}}''',order)
   page.screenshot(path=out/f'{name}-{order}.png');result.append({'name':name,'order':order,**values})
  assert not errs and not req,(errs,req);ctx.close()
 b.close()
(out/'results.json').write_text(json.dumps(result,indent=2));print(result)

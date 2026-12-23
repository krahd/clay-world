from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,time,json
html=Path(sys.argv[1]).read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True);c=b.new_context(viewport={'width':1200,'height':850},offline=True);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html,wait_until='load');page.wait_for_function("document.getElementById('view').dataset.rendered==='0'");page.evaluate('''()=>{window.trace=[];let el=document.getElementById('view');new MutationObserver(()=>{let n=Number(el.dataset.rendered);if(window.trace.at(-1)!==n)window.trace.push(n)}).observe(el,{attributes:true,attributeFilter:['data-rendered']});}''')
 t=time.monotonic();page.locator('#play').click();page.wait_for_function("document.getElementById('view').dataset.rendered==='96' && document.getElementById('play').textContent==='Return'",timeout=50000);elapsed=time.monotonic()-t
 trace=page.evaluate('window.trace');assert all(x in trace for x in range(1,97)),[x for x in range(1,97) if x not in trace];assert not errors
 print(json.dumps({'viewpoints_presented':len(trace),'elapsed_seconds_single_local_trial':round(elapsed,2),'page_errors':errors,'final_hold':True}));b.close()

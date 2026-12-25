from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json

def run(html,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);source=Path(html).read_text();results=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for w,h in [(1440,900),(1024,768),(390,844),(844,390)]:
            page=b.new_page(viewport={'width':w,'height':h},offline=True);errors=[];requests=[]
            page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(source)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate('Math.max(...points(95).map((p,i)=>Math.hypot(p[0]-starts[i][0],p[1]-starts[i][1])))')<1e-9
            hashes=[]
            for t in [0,24,43,67,95,0,95]:
                page.locator('#seek').evaluate('(e,t)=>{e.value=t;e.dispatchEvent(new Event("input"))}',t)
                hashes.append(page.locator('canvas').evaluate('e=>e.toDataURL()'))
                if w==1440 and len(hashes)<=5:page.screenshot(path=str(out/f'{t}.png'))
            assert len(set(hashes[:5]))==5 and hashes[0]==hashes[5] and hashes[4]==hashes[6]
            page.locator('#play').click();page.wait_for_timeout(350);assert page.locator('#play').inner_text()=='Pausar';page.locator('#play').click();assert page.locator('#play').inner_text()=='Continuar'
            assert not errors and not requests,(errors,requests)
            results.append({'viewport':[w,h],'distinct_frames':5,'deterministic_seek':True,'play_pause':True,'no_network':True});page.close()
        print(json.dumps({'chromium':b.version,'profiles':results},indent=2));b.close()
if __name__=='__main__':run(*sys.argv[1:])

from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1440,900),(390,844),(320,640)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=w<500,reduced_motion='reduce')
        errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html)
        words=page.locator('.word'); boxes=words.evaluate_all('(es)=>es.map(e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})'); full=page.locator('#accessible').text_content()
        assert len(boxes)==94, len(boxes)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/f'{w}-letter.png'),full_page=True)
        page.get_by_role('button',name='Read again').click()
        assert page.locator('#accessible').text_content()=='I have no address.\n\nI am still at the window.\n\nDo not close the door.'
        assert words.evaluate_all('(es)=>es.every(e=>getComputedStyle(e).opacity===(e.classList.contains("keep")?"1":"0"))')
        assert boxes==words.evaluate_all('(es)=>es.map(e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})')
        page.screenshot(path=str(out/f'{w}-residue.png'),full_page=True)
        page.get_by_role('button',name='Restore letter').press('Enter')
        assert page.locator('#accessible').text_content()==full
        assert words.evaluate_all('(es)=>es.every(e=>getComputedStyle(e).opacity==="1")')
        assert not errors and not requests,(errors,requests);page.close()
    page=b.new_page(viewport={'width':1440,'height':900});page.set_content(html);page.get_by_role('button',name='Read again').click();page.wait_for_timeout(2600);assert page.locator('.word:not(.keep)').first.evaluate('(e)=>getComputedStyle(e).opacity')=='0';page.close();b.close()
print('Desktop, two touch-emulated sizes, unchanged word geometry, restoration, reduced motion and completed fade passed.')

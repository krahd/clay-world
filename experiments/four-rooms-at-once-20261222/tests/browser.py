from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,time
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
reports=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
    for name,opts in [('desktop',{'viewport':{'width':1280,'height':850}}),('portrait',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1})]:
        ctx=browser.new_context(**opts,offline=True,reduced_motion='reduce');page=ctx.new_page();errs=[];requests=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.set_content(html,wait_until='load');page.screenshot(path=str(out/f'{name}-initial.png'))
        rooms=page.locator('.room');assert rooms.count()==4
        if name=='portrait':rooms.nth(2).tap()
        else:rooms.nth(2).focus();page.keyboard.press('Enter')
        assert page.locator('#line').inner_text().startswith('The chair beside');assert page.locator('#play').inner_text()=='Continue'
        page.locator('#play').click();page.wait_for_timeout(700);page.locator('#play').click();t1=page.evaluate('t');assert .3<t1<2
        page.wait_for_timeout(150);assert page.evaluate('t')==t1
        page.evaluate('t=36;update(true)');rooms.nth(1).click();assert page.locator('#line').inner_text().startswith('The woman from downstairs');assert page.evaluate('t')==36
        page.screenshot(path=str(out/f'{name}-room.png'))
        for j in range(8):
            page.evaluate(f't={j*12};update(true)')
            assert page.evaluate('Object.entries(objectState(sceneAt(t,score))).every(([id,v])=>document.getElementById(id).getAttribute("visibility")===(v?"visible":"hidden"))')
            for i in range(4):
                rooms.nth(i).click();assert page.locator('#line').inner_text()==page.evaluate(f'score.rooms[{i}].lines[{j}]')
        page.evaluate('t=duration(score);update(true)');assert page.locator('#play').inner_text()=='Begin again';assert page.locator('#line').inner_text()==''
        page.screenshot(path=str(out/f'{name}-ending.png'));page.locator('#restart').click();assert page.locator('#line').inner_text().startswith('There are four rooms')
        page.locator('summary').click();assert page.locator('#all article p').count()==28
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errs and not requests,(errs,requests)
        reports.append({'profile':name,'controlled_samples':32,'ordinary_time_seconds':t1,'errors':errs,'http_requests':requests,'transcript_fragments':28});ctx.close()
    browser.close()
(out/'results.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports))

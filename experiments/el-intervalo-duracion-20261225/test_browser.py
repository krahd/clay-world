from pathlib import Path
import sys, math, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
source=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(1200,1000),(1024,768),(390,844),(320,568)]:
        c=browser.new_context(viewport={'width':w,'height':h},has_touch=True,offline=True,accept_downloads=True)
        p=c.new_page();errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.set_content(source)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        el=p.locator('#sheet');r=el.bounding_box();session=c.new_cdp_session(p)
        def pt(i,x,y):return {'id':i,'x':r['x']+r['width']*x,'y':r['y']+r['height']*y}
        def touch(kind,pts):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':pts})
        def count():return p.evaluate('marks.length')
        touch('touchStart',[pt(1,.15,.2)]);p.wait_for_timeout(120);assert count()==0
        touch('touchStart',[pt(1,.15,.2),pt(2,.85,.2)]);p.wait_for_timeout(300);assert count()>=3
        a=p.evaluate('ink.getImageData(600,160,1,1).data[3]');n=count();p.wait_for_timeout(900);b=p.evaluate('ink.getImageData(600,160,1,1).data[3]');assert b>a and count()>n
        for i in range(1,11):
            y=.2+.04*i;touch('touchMove',[pt(1,.15,y),pt(2,.85,y)]);p.wait_for_timeout(65)
        disparity=p.evaluate('Math.max(...marks.map(m=>Math.abs(m[1]-m[3])))');assert disparity<1,disparity
        # Distinct dwell lines and an asymmetric sweep; one stationary partner contributes.
        p.wait_for_timeout(600)
        for i in range(1,21):
            t=i/20;touch('touchMove',[pt(1,.15+.22*t,.6+.18*math.sin(t*math.pi)),pt(2,.85,.6)]);p.wait_for_timeout(60)
        p.wait_for_timeout(1100);touch('touchEnd',[]);n=count();p.wait_for_timeout(150);assert count()==n
        assert p.locator('#status').inner_text()=='La hoja queda.'
        if w==1200:el.screenshot(path=str(out/'synthetic-sheet.png'))
        with p.expect_download() as d:p.locator('#save').click()
        f=out/f'{w}.svg';d.value.save_as(str(f));lines=ET.parse(f).findall('.//{http://www.w3.org/2000/svg}line');assert len(lines)==n and all(l.attrib['stroke-opacity']=='0.035' for l in lines)
        p.on('dialog',lambda d:d.accept());p.locator('#clear').click();assert count()==0
        el.focus();p.keyboard.down('f');p.wait_for_timeout(100);assert count()==0;p.keyboard.down('Enter');p.wait_for_timeout(180);assert count()>0
        p.keyboard.up('Enter');n=count();p.keyboard.down('d');p.wait_for_timeout(140);p.keyboard.up('d');p.keyboard.up('f');assert count()==n
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h}: dwell alpha {a}->{b}, synchronous translation disparity {disparity:.4f}, {len(lines)} SVG exposures, release/keyboard/reset passed',flush=True);c.close()
    # deterministic model probes of integration and delayed frame cap
    p=browser.new_page();p.set_content(source)
    result=p.evaluate('''() => {active.set(1,{x:100,y:200});active.set(2,{x:1100,y:200});for(let i=0;i<20;i++)sample(50);let n=marks.length;sample(1000);let capped=marks.length-n;active.delete(2);sample(100);return {n,capped,final:marks.length}}''')
    assert result=={'n':20,'capped':2,'final':22},result
    print('model: 20 samples per nominal second; delayed frame capped to 2; no unilateral deposition',flush=True);browser.close()

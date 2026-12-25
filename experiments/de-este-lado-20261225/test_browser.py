from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import sys
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height,zoom in [(1440,900,False),(390,844,False),(320,568,True),(844,390,False)]:
        p=browser.new_page(viewport={'width':width,'height':height},accept_downloads=True)
        errs=[];req=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('request',lambda r:req.append(r.url));p.route('**/*',lambda r:r.abort());p.set_content(html)
        if zoom:p.add_style_tag(content='html{font-size:200%}')
        def click(id):p.locator('#'+id).click()
        def screen(pt):return p.locator('#sheet').evaluate('(s,pt)=>{const q=new DOMPoint(...pt).matrixTransform(s.getScreenCTM());return [q.x,q.y]}',pt)
        def draw(pts):
            p.locator('#sheet').scroll_into_view_if_needed();p.mouse.move(*screen(pts[0]));p.mouse.down()
            for q in pts[1:]:p.mouse.move(*screen(q),steps=5)
            p.mouse.up()
        def check():assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'overflow'
        check();click('start');click('ready');check();draw([(100,300),(700,300)]);assert p.locator('#own path').count()==1
        draw([(150,100),(150,140)]);click('undo');assert p.locator('#own path').count()==1
        click('pass');assert p.locator('#stage').is_hidden();click('ready');assert p.locator('#orientation').get_attribute('transform')=='translate(800 600) rotate(180)';assert p.locator('#reveal path').count()==0
        draw([(400,80),(400,520)]);assert p.locator('#reveal path').count()==1
        if width==1440:
            path=out/'partial.png';p.locator('#sheet').screenshot(path=str(path));im=Image.open(path).convert('RGB');w,h=im.size
            # use actual screen CTM, not element aspect assumptions
            box=p.locator('#sheet').bounding_box();
            def sample(x,y):
                a,b=screen([x,y]);return im.getpixel((round(a-box['x']),round(b-box['y'])))
            # Horizontal previous graphite stroke is visible near crossing only.
            near=sample(418,300);far=sample(550,300);assert sum(near)<sum(far)-100,(near,far)
        click('pass');click('ready');draw([(160,90),(180,150),(260,220),(340,270),(410,310),(480,390),(560,450),(630,470)]);click('pass');click('ready');draw([(150,470),(240,440),(330,390),(420,280),(510,210),(650,150)]);click('pass');click('ready');p.locator('#sheet').focus();p.keyboard.press('Space');p.keyboard.press('ArrowRight');p.keyboard.press('ArrowDown');p.keyboard.press('Space');assert p.locator('#own path').count()==3;click('pass');click('ready');draw([(90,200),(230,160),(400,200),(540,330),(700,400)]);click('pass');assert p.locator('#finish').is_visible();assert p.locator('#other').get_attribute('mask') is None;assert p.locator('#own path').count()==3 and p.locator('#other path').count()==3
        check();click('rotate');assert '180' in p.locator('#orientation').get_attribute('transform');click('rotate');
        if width==1440:p.locator('#sheet').screenshot(path=str(out/'final.png'))
        with p.expect_download() as dl:click('save')
        downloaded=out/f'{width}-drawing.svg';dl.value.save_as(downloaded);assert downloaded.read_text().count('<path')==6
        click('restart');assert p.locator('#intro').is_visible();click('start');click('ready');assert p.locator('#own path').count()==0;assert not errs and not req,(errs,req);p.close();print(f'{width}x{height} zoom={zoom}: pass')
    browser.close()

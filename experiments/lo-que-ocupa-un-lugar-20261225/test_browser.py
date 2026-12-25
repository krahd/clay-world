from pathlib import Path
import sys, json
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
html=Path(sys.argv[1]).read_text(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
profiles=[(1440,1000,1),(1024,768,1),(390,844,1),(320,640,2),(844,390,1)]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);print(b.version)
    for w,h,zoom in profiles:
        page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce');errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
        page.set_content(html);page.evaluate(f'document.documentElement.style.fontSize="{16*zoom}px"')
        assert page.locator('#play').inner_text()=='Reproducir'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('canvas').bounding_box()['width']>0
        def seek(t):
            page.locator('#seek').evaluate('(el,t)=>{el.value=t;el.dispatchEvent(new Event("input"))}',t)
            assert abs(float(page.locator('#seek').input_value())-t)<.11
            return page.locator('canvas').evaluate('(el)=>el.toDataURL()')
        a,c,m,d,f=[seek(t) for t in [0,33.5,60,93.5,120]]
        assert len(set([a,c,m,d,f]))==5
        # Compare dark masks reflected around the canvas centre. Allow blur-boundary rounding.
        import base64
        def mask(data):
            im=Image.open(BytesIO(base64.b64decode(data.split(',')[1]))).convert('L')
            return im.point(lambda v:255 if v<120 else 0).convert('1')
        ma,mf=mask(a),mask(f).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        from PIL import ImageChops
        mismatch=ImageChops.logical_xor(ma,mf).histogram()[255]
        area=ma.histogram()[255];assert mismatch/area<.015,(mismatch,area)
        assert page.locator('#play').inner_text()=='Repetir'
        page.locator('#play').click();page.wait_for_timeout(450)
        assert 0<float(page.locator('#seek').input_value())<2
        page.locator('#play').click();t=page.locator('#seek').input_value();page.wait_for_timeout(200);assert page.locator('#seek').input_value()==t
        seek(60);page.screenshot(path=str(out/f'{w}x{h}-{zoom}.png'),full_page=True)
        assert not errors and not requests,(errors,requests)
        print(f'{w}x{h} root {zoom*100}%: distinct projections, reflected mask, seek/pause/replay, zero network/errors; mask mismatch {mismatch/area:.3%}')
        page.close()
    # Normal-motion preference starts the clock without a click.
    page=b.new_page(viewport={'width':900,'height':800});page.set_content(html);page.wait_for_timeout(500);assert float(page.locator('#seek').input_value())>0;page.close();b.close()

"""Reproduce using the exact Artist edition, not a modified simulation.
python retrace.py /path/to/preview.html
Requires Python, Playwright, Chromium (/usr/bin/chromium), Pillow, NumPy.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
import numpy as np, hashlib, json, math, base64, sys
source=Path(sys.argv[1]); raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='489c93f789d959ab4a93fe2022775a64131966317b7b9d6dca6bc8d996a564a2'
out=Path(__file__).parent/'evidence';out.mkdir(exist_ok=True)
pts=[(250+480*t,225+112*math.sin(math.pi*t)) for t in np.linspace(0,1,49)]
y,x=np.indices((640,960)); distance=np.full((640,960),np.inf)
for a,b in zip(pts,pts[1:]):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1)
    distance=np.minimum(distance,np.hypot(x-a[0]-t*dx,y-a[1]-t*dy))
core=distance<10; rim=(distance>=20)&(distance<36)
records=[]; images=[]; initial=None
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1100,'height':850},device_scale_factor=1)
    errors=[]; external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.set_content(raw.decode()); canvas=page.locator('canvas');canvas.wait_for(); box=canvas.bounding_box();s=min(box['width']/960,box['height']/640);ox=box['x']+(box['width']-960*s)/2;oy=box['y']+(box['height']-640*s)/2
    def capture(label):
        global initial
        page.wait_for_timeout(120)
        png=page.evaluate("document.querySelector('canvas').toDataURL('image/png').split(',')[1]")
        fn=out/(label+'.png');fn.write_bytes(base64.b64decode(png)); im=Image.open(fn).convert('RGB'); arr=np.asarray(im).astype(float).mean(2)
        if initial is None: initial=arr.copy()
        state=page.evaluate('''()=>({count:X.length,mass:M.reduce((a,b)=>a+b,0),moved:X.reduce((n,v,i)=>n+(Math.hypot(v-X0[i],Y[i]-Y0[i])>.1?1:0),0)})''')
        records.append(dict(stage=label,core_luma_delta=round(float((arr-initial)[core].mean()),3),rim_luma_delta=round(float((arr-initial)[rim].mean()),3),changed_pixels=int(np.sum(arr!=initial)),**state));images.append((label,im.copy()))
    def stroke(path):
        xx,yy=path[0];page.mouse.move(ox+xx*s,oy+yy*s);page.mouse.down()
        for xx,yy in path[1:]:page.mouse.move(ox+xx*s,oy+yy*s)
        page.mouse.up()
    capture('initial');stroke(pts);capture('one-pass');stroke(pts[::-1]);capture('return-pass')
    for k in range(3):stroke(pts);stroke(pts[::-1])
    capture('eight-passes')
    assert not errors and not external
    assert len(set((v['mass'],v['count']) for v in records))==1
    browser.close()
labels=['Untouched sheet','One pass','Return along the same path','Eight passes, alternating direction']
contact=Image.new('RGB',(1240,850),'#e7e3db'); draw=ImageDraw.Draw(contact)
for i,(_,im) in enumerate(images):
    x0=14+(i%2)*616;y0=10+(i//2)*420
    draw.text((x0+6,y0+4),labels[i],fill='#2d2923');contact.paste(im.resize((600,400)),(x0,y0+22))
contact.save(out/'retrace-comparison.jpg',quality=94)
(out/'results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(raw).hexdigest(),'core_definition':'distance < 10 canvas units from path','rim_definition':'20 <= distance < 36 canvas units from path','luma':'mean RGB, 0-255; delta from initial','records':records,'page_errors':errors,'external_requests':external},indent=2)+'\n')
print(json.dumps(records,indent=2))

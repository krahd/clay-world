from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
import numpy as np, json, sys
p=Path(__file__).parent
results={}
original=Path(sys.argv[1]) if len(sys.argv)>1 else p.parent.parent/"dependency/original.html"
evidence=p.parent.parent/"evidence"
evidence.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for edition in ['original','candidate']:
  page=b.new_page(viewport={'width':1100,'height':800},device_scale_factor=1)
  errors=[]; external=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  src=(original if edition=='original' else p/'candidate.html').read_text()
  page.set_content(src)
  initial=page.evaluate('''()=>({png:canvas.toDataURL(),mass:M.reduce((a,b)=>a+b,0),count:X.length})''')
  for label,n in [('coarse',20),('fine',480),('stationary',20)]:
   # Invoke the actual event-independent stroke core with known equal geometry,
   # avoiding Playwright's OS coordinate quantization and scheduling effects.
   state=page.evaluate('''({n,stationary})=>{X.set(X0);Y.set(Y0);if(typeof distanceToSample!=='undefined')distanceToSample=2.4;push(240,320,0,0,2.2);for(let i=0;i<n;i++){let a={x:240+480*i/n,y:320},b={x:240+480*(i+1)/n,y:320};stroke(a,b);if(stationary)for(let j=0;j<10;j++)stroke(b,b)}draw();return {mass:M.reduce((a,b)=>a+b,0),count:X.length,bounds:X.every((v,i)=>v>=1&&v<=W-2&&Y[i]>=1&&Y[i]<=H-2)}}''',{'n':n,'stationary':label=='stationary'})
   assert state=={'mass':initial['mass'],'count':initial['count'],'bounds':True}
   page.locator('canvas').screenshot(path=str(evidence/f'{edition}-{label}.png'))
  # Real event routes: drag, exact reset, keyboard, and reset again.
  page.get_by_role('button',name='Otra hoja').click();page.wait_for_timeout(100)
  assert page.evaluate('canvas.toDataURL()')==initial['png']
  c=page.locator('canvas');r=c.bounding_box();scale=min(r['width']/960,r['height']/640);ox=r['x']+(r['width']-960*scale)/2;oy=r['y']+(r['height']-640*scale)/2
  page.mouse.move(ox+240*scale,oy+320*scale);page.mouse.down();page.mouse.move(ox+720*scale,oy+320*scale,steps=30);page.mouse.up();page.wait_for_timeout(100)
  assert page.evaluate('canvas.toDataURL()')!=initial['png']
  page.get_by_role('button',name='Otra hoja').click();page.wait_for_timeout(100);assert page.evaluate('canvas.toDataURL()')==initial['png']
  c.focus();page.keyboard.down('Space');page.keyboard.press('ArrowRight');page.keyboard.up('Space');c.blur();page.wait_for_timeout(100);assert page.evaluate('canvas.toDataURL()')!=initial['png']
  assert not errors and not external
  page.close()
  arr=[np.array(Image.open(evidence/f'{edition}-{label}.png').convert('RGB'),dtype=np.int16) for label in ['coarse','fine','stationary']]
  results[edition]={label:{'mean_absolute_rgb':float(np.abs(arr[0]-a).mean()),'changed_pixels':int(np.any(arr[0]!=a,axis=2).sum())} for label,a in zip(['fine','stationary'],arr[1:])}
  results[edition]['grains']=initial['count'];results[edition]['mass']=initial['mass']
 b.close()
# Crop the actual screenshots around the track, preserving real renderings.
labels=['coarse','fine','stationary']; editions=['original','candidate']; tiles=[]
for e in editions:
 for label in labels:
  im=Image.open(evidence/f'{e}-{label}.png').convert('RGB');w,h=im.size; im=im.crop((int(w*.19),int(h*.36),int(w*.81),int(h*.64)));im.thumbnail((390,180));tiles.append(im)
W=3*410;H=2*220;out=Image.new('RGB',(W,H),'#e8e4dc');d=ImageDraw.Draw(out)
for i,im in enumerate(tiles):
 x=i%3*410+10;y=i//3*220+28;out.paste(im,(x,y));d.text((x,y-18),f'{editions[i//3]} / {labels[i%3]}',fill='#24231f')
out.save(p/'comparison.jpg',quality=94)
(p/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))

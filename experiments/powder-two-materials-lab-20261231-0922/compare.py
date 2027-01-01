from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import zipfile,io,hashlib,json,sys

# Point this at the folder containing the original immutable Library archives.
root=Path(sys.argv[1]); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
works=[('contrahuella','clay-world-el-sitio-de-una-piedra-contrahuella-20261226-2206.zip'),('distancia','clay-world-copia-de-uso-distancia-20261231-0405.zip')]
rows=[]; images=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,archive in works:
  data=(root/archive).read_bytes()
  with zipfile.ZipFile(io.BytesIO(data)) as z:
   member=next(n for n in z.namelist() if n.startswith(('work/experiments/','public-port/experiments/')) and n.endswith(('preview.html','index.html')))
   source=z.read(member)
  page=b.new_page(viewport={'width':1440,'height':1000}); errors=[]; requests=[]
  page.on('pageerror',lambda err: errors.append(str(err)));page.on('request',lambda req: requests.append(req.url))
  page.set_content(source.decode('utf-8'));page.wait_for_timeout(150)
  c=page.locator('canvas');box=c.bounding_box(); w,h=c.evaluate('(c)=>[c.width,c.height]');
  before=c.screenshot(); (out/(name+'-before.png')).write_bytes(before)
  # Same sheet-relative left-to-right passage, crossing the graphite block's right edge.
  y=box['y']+box['height']*.54;start=box['x']+box['width']*.70;end=box['x']+box['width']*.96
  page.mouse.move(start,y);page.mouse.down();page.mouse.move(end,y,steps=48);page.mouse.up();page.wait_for_timeout(200)
  after=c.screenshot(); (out/(name+'-after.png')).write_bytes(after)
  rows.append(dict(name=name,archive_sha256=hashlib.sha256(data).hexdigest(),source_sha256=hashlib.sha256(source).hexdigest(),canvas=[w,h],errors=errors,requests=requests,changed=before!=after))
  images.append((name,Image.open(io.BytesIO(before)).convert('RGB'),Image.open(io.BytesIO(after)).convert('RGB')))
  page.close()
 b.close()
(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
canvas=Image.new('RGB',(1200,920),'#e7e5e1');d=ImageDraw.Draw(canvas)
for i,(name,before,after) in enumerate(images):
 for j,im in enumerate([before,after]):
  x=j*600;y=i*460;d.text((x+12,y+12),name+' / '+['initial','after passage'][j],fill='#292929');im.thumbnail((580,420));canvas.paste(im,(x+(600-im.width)//2,y+30))
canvas.save(out/'gesture-comparison.jpg',quality=94)
print(json.dumps(rows,indent=2))

from pathlib import Path
from html.parser import HTMLParser
import base64, io, sys
import numpy as np
from PIL import Image
class Parse(HTMLParser):
    def __init__(self):super().__init__();self.images=[]
    def handle_starttag(self,tag,attrs):
        if tag=='img':self.images.append(dict(attrs))
p=Parse();p.feed(Path(sys.argv[1]).read_text());assert len(p.images)==3
triptych=Image.open(sys.argv[2]);assert triptych.size==(2580,1240)
ink=[]
for i,a in enumerate(p.images):
    assert a['alt'] and a['src'].startswith('data:image/png;base64,')
    im=Image.open(io.BytesIO(base64.b64decode(a['src'].split(',',1)[1])))
    assert im.size==(760,1060)
    arr=np.array(im); assert np.array_equal(arr,np.array(triptych.crop((90+i*820,90,850+i*820,1150))))
    ink.append(244-arr[:,:,0].astype(float))
assert ink[0].mean()>ink[1].mean()>ink[2].mean()>0
assert np.any(ink[1]-ink[0]>80) and np.any(ink[2]-ink[1]>80)
print('PASS: three exact panels, triptych 2580x1240, locally nonmonotonic impressions, embedded assets only')
print('Mean red-channel darkness:',*[round(a.mean(),2) for a in ink])

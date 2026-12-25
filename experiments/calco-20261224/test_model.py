from pathlib import Path
from html.parser import HTMLParser
import base64, io, re, sys
import numpy as np
from PIL import Image
from build import create_maps,png_bytes,LINES,W,H
class Parse(HTMLParser):
    def __init__(self):super().__init__();self.in_pre=False;self.text=''
    def handle_starttag(self,t,a):
        if t=='pre':self.in_pre=True
    def handle_endtag(self,t):
        if t=='pre':self.in_pre=False
    def handle_data(self,d):
        if self.in_pre:self.text+=d
p=Path(sys.argv[1]);h=p.read_text();m=re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)',h);assert m
raw=base64.b64decode(m.group(1));image,mask=create_maps();neutral,_=create_maps(0)
assert raw==png_bytes(image)
a=np.asarray(image).astype(np.int16);b=np.asarray(neutral).astype(np.int16)
assert a.shape==(H,W,3)
assert np.array_equal(a[:,:,2],b[:,:,2]),'No ink or lettering in albedo'
diff=np.abs(a[:,:,:2]-b[:,:,:2]).max(axis=2)
assert (diff>8).sum()>10000 and (diff>8).sum()<W*H*.09
assert diff.max()>25
assert (np.asarray(mask)>15).sum()>10000
# The signed surface slopes of a groove must be present in both directions.
for k in range(2):assert (a[:,:,k]-b[:,:,k]).min()<-20 and (a[:,:,k]-b[:,:,k]).max()>20
assert not re.search(r'(?:src|href)\s*=\s*[\"\'](?:https?:|//)',h)
assert '@@MAP@@' not in h and '@@TEXT@@' not in h
parser=Parse();parser.feed(h);assert parser.text=='\n'.join(t for t,*_ in LINES if t)
print('PASS exact normal-map bytes, unmarked albedo, signed relief, transcription, no external asset URLs')
print('Changed slope pixels >8:',int((diff>8).sum()),'of',W*H)

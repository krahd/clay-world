from pathlib import Path
from html.parser import HTMLParser
import hashlib, re
from build import sources, build, ROOT
one=(ROOT/'room-one.txt').read_bytes()
assert hashlib.sha256(one).hexdigest()=='b2cf3ae3881d46a77db0685b1d83a9f2c9f44cb156d687ff3f000ee0892601c1'
a,b=sources()
assert '\n\n'.join(a).strip()==one.decode().strip()
assert '\n@cue\n'.join(b).split()==(ROOT/'room-two.txt').read_text().split()
class Extract(HTMLParser):
    def __init__(self): super().__init__(); self.room=None; self.p=False; self.buf=[]; self.lines={'one':[],'two':[]}
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='article': self.room=d['class']
        if tag=='p' and self.room: self.p=True;self.buf=[];self.kind=d['class']
        if tag=='span' and self.p and self.kind=='speech': self.buf.append(': ')
    def handle_data(self,data):
        if self.p: self.buf.append(data)
    def handle_endtag(self,tag):
        if tag=='p' and self.p: self.lines[self.room].append(('@stage ' if self.kind=='stage' else '')+''.join(self.buf));self.p=False
        if tag=='article': self.room=None
h=build(); assert h==build(); p=Extract();p.feed(h)
for room,sections in [('one',a),('two',b)]:
    expected=[l for s in sections for l in s.splitlines() if l]
    assert p.lines[room]==expected,room
    print(room,len(expected),'units exact')
assert h.count('class="phase"')==4
print('Original SHA256 retained; deterministic HTML; exact rendered text; four cue phases.')

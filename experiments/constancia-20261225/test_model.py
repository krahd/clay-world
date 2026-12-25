from pathlib import Path
from html.parser import HTMLParser
import re,sys
from build import render,ROOT
class Read(HTMLParser):
    def __init__(self): super().__init__();self.mode=None;self.p=False;self.hidden=False;self.full={'full':[],'residue':[],'reading':[]};self.visible=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='div' and a.get('class')=='body':self.mode='residue' if a.get('aria-hidden')=='true' else 'full'
        if tag=='div' and a.get('class')=='sr-only':self.mode='reading'
        if tag=='p' and self.mode and a.get('class')!='note':
            self.p=True;self.full[self.mode].append('')
            if self.mode=='residue':self.visible.append('')
        if tag=='span' and self.mode=='residue' and a.get('class')=='omitted':assert a['aria-hidden']=='true';self.hidden=True
    def handle_endtag(self,tag):
        if tag=='p':self.p=False
        if tag=='span':self.hidden=False
    def handle_data(self,data):
        if self.p:
            self.full[self.mode][-1]+=data
            if self.mode=='residue' and not self.hidden:self.visible[-1]+=data
out=Path(sys.argv[1]).read_text(encoding='utf-8');assert out==render()
p=Read();p.feed(out)
source=(ROOT/'statement.txt').read_text().strip().split('\n\n')
assert p.full['full']==p.full['residue']==[s.replace('|','') for s in source]
assert p.visible==[''.join(s.split('|')[1::2]) for s in source]
assert p.full['reading']==[' '.join(c.strip() for c in s.split('|')[1::2]) for s in source]
assert len(source)==4 and all(p.visible)
assert not re.search(r'(?:https?://|<script|<iframe|<img)',out)
print('Exact common source, exact subtractive edition, accessible reading, no external resources:',len(source),'paragraphs')

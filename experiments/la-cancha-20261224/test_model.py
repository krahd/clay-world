from pathlib import Path
from html.parser import HTMLParser
from build import render, ROOT
import sys
class Reader(HTMLParser):
    def __init__(self): super().__init__(); self.tag=None; self.blocks=[]; self.lang=None
    def handle_starttag(self,tag,attrs):
        if tag=='html': self.lang=dict(attrs).get('lang')
        if tag in ('h2','p'): self.tag=tag;self.blocks.append('')
    def handle_data(self,data):
        if self.tag:self.blocks[-1]+=data
    def handle_endtag(self,tag):
        if tag==self.tag:self.tag=None
s=Path(sys.argv[1]).read_text(encoding='utf-8')
r=Reader();r.feed(s)
expected=[b.removeprefix('# ') for b in (ROOT/'story.txt').read_text().strip().split('\n\n')]
assert s==render() and r.blocks==expected and r.lang=='es'
assert [b for b in expected if b in ('Omar','Natalia')]==['Omar','Natalia','Omar']
assert 'script' not in s and '@@STORY@@' not in s
print('Exact text:',len(expected),'blocks;',sum(len(b.split()) for b in expected if b not in ('Omar','Natalia')),'words excluding section headings')

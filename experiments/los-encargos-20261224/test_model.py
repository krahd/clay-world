from pathlib import Path
from html.parser import HTMLParser
from build import render, ROOT
import sys
class Reader(HTMLParser):
    def __init__(self):super().__init__();self.inside=False;self.blocks=[];self.lang=None
    def handle_starttag(self,tag,attrs):
        if tag=='html':self.lang=dict(attrs).get('lang')
        if tag=='p':self.inside=True;self.blocks.append('')
    def handle_data(self,data):
        if self.inside:self.blocks[-1]+=data
    def handle_endtag(self,tag):
        if tag=='p':self.inside=False
s=Path(sys.argv[1]).read_text(encoding='utf-8');r=Reader();r.feed(s)
expected=(ROOT/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert s==render() and r.blocks==expected and r.lang=='es'
assert '<script' not in s and '@@STORY@@' not in s
print('Exact text:',len(expected),'paragraphs;',sum(len(b.split()) for b in expected),'words')

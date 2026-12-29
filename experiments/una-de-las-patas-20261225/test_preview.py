from pathlib import Path
from html.parser import HTMLParser
import sys
class Parse(HTMLParser):
    def __init__(self): super().__init__(); self.p=False; self.text=[]; self.buf=''
    def handle_starttag(self,tag,attrs):
        if tag=='p': self.p=True; self.buf=''
    def handle_endtag(self,tag):
        if tag=='p': self.p=False; self.text.append(self.buf)
    def handle_data(self,data):
        if self.p:self.buf+=data
root=Path(__file__).resolve().parent
expected=[v for row in (root/'poema.tsv').read_text(encoding='utf-8').splitlines() for v in row.split('\t')]
p=Parse(); p.feed(Path(sys.argv[1]).read_text(encoding='utf-8'))
assert p.text==expected and len(p.text)==30
print('PASS: 15 ordered pairs, both voices exact')

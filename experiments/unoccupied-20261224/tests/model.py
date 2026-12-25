from pathlib import Path
from html.parser import HTMLParser
from tempfile import TemporaryDirectory
import subprocess,sys
root=Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.paragraphs=[]; self.active=False
    def handle_starttag(self,tag,attrs):
        if tag=='p': self.paragraphs.append(''); self.active=True
    def handle_endtag(self,tag):
        if tag=='p': self.active=False
    def handle_data(self,text):
        if self.active: self.paragraphs[-1]+=text
with TemporaryDirectory() as d:
    a,b=[Path(d)/n for n in ('a.html','b.html')]
    for p in (a,b): subprocess.run([sys.executable,str(root/'tools/build.py'),str(p)],check=True)
    assert a.read_bytes()==b.read_bytes()
    parser=Parser(); parser.feed(a.read_text())
    assert parser.paragraphs==root.joinpath('story.txt').read_text().strip().split('\n\n')
    print(len(parser.paragraphs),'paragraphs;',sum(len(p.split()) for p in parser.paragraphs),'words; exact text and reproducibility passed')

from pathlib import Path
from html.parser import HTMLParser
import subprocess,sys,tempfile
root=Path(__file__).resolve().parents[1]
class Reader(HTMLParser):
    def __init__(self): super().__init__(); self.inside=False; self.paragraphs=[]
    def handle_starttag(self,t,a):
        if t=='p': self.inside=True; self.paragraphs.append('')
    def handle_endtag(self,t):
        if t=='p': self.inside=False
    def handle_data(self,d):
        if self.inside: self.paragraphs[-1]+=d
with tempfile.TemporaryDirectory() as td:
    a,b=[Path(td)/n for n in ('a.html','b.html')]
    for f in (a,b): subprocess.run([sys.executable,str(root/'tools/build.py'),str(f)],check=True)
    assert a.read_bytes()==b.read_bytes()
    r=Reader(); r.feed(a.read_text(encoding='utf-8'))
    source=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    assert r.paragraphs==source
    print(f'{len(source)} paragraphs; {sum(len(p.split()) for p in source)} words; exact text and deterministic build')
